import time
from langchain_classic.agents import AgentExecutor, create_react_agent
# pyrefly: ignore [missing-import]
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq

from backend.config import GROQ_API_KEY, LLM_MODEL
from backend.prompts.system_prompt import SYSTEM_PROMPT
from backend.tools.sales_tool import get_db_schema, execute_sales_query
from backend.tools.inventory_tool import execute_inventory_query
from backend.tools.promotion_tool import execute_promotion_query
from backend.tools.pdf_search_tool import search_pdf_documents
from backend.database import get_all_tables_schemas
from backend.services.chart_service import extract_charts_from_text
from backend.services.mlflow_service import log_llm_interaction
from backend.utils.history import save_chat_message, load_chat_history
from backend.models import ChatResponse, ChartData

def get_llm() -> ChatGroq:
    """
    Initializes and returns the ChatGroq model.
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set. Please add it to your backend/.env file.")
    return ChatGroq(
        model=LLM_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0.0
    )

def run_analytics_agent(query: str, session_id: str) -> ChatResponse:
    """
    Runs the ReAct Agent on the user's natural language query and logs usage to MLflow.
    """
    start_time = time.time()
    
    # 0. Bypassing for simple greetings or general conversational triggers
    clean_query = query.lower().strip().replace("?", "").replace(".", "")
    greetings = {"hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening", "hola", "help"}
    if clean_query in greetings or clean_query.startswith("hello ") or clean_query.startswith("hi "):
        greeting_response = (
            "### Summary\n"
            "Hello! I am InsightAI, your AI business analytics assistant.\n\n"
            "### Key Metrics\n"
            "* System status: Online & active\n"
            "* Available Databases: SQLite (Sales/Inventory/Promotions), ChromaDB (RAG PDFs)\n\n"
            "### Insights\n"
            "I can run complex aggregations on your business tables or search through vectorized files for semantic information.\n\n"
            "### Recommendation\n"
            "To start analysis:\n"
            "1. Upload a CSV file in the **CSV Analytics** tab to populate SQLite tables.\n"
            "2. Upload a PDF guide in the **PDF Documents** tab.\n"
            "3. Ask a question like: *'Which branch had the highest gross income?'* or *'Search company guidelines'*"
        )
        save_chat_message(session_id, "user", query)
        save_chat_message(session_id, "assistant", greeting_response)
        
        execution_time = time.time() - start_time
        log_llm_interaction(
            query=query,
            session_id=session_id,
            response_text=greeting_response,
            latency=execution_time,
            charts_count=0,
            model_name=LLM_MODEL,
            status="SUCCESS"
        )
        
        return ChatResponse(
            response=greeting_response,
            session_id=session_id,
            charts=[]
        )

    try:
        # 1. Setup LLM & Tools
        llm = get_llm()
        tools = [
            get_db_schema, 
            execute_sales_query, 
            execute_inventory_query, 
            execute_promotion_query, 
            search_pdf_documents
        ]
        
        # 2. Build Prompt Template
        schemas = get_all_tables_schemas()
        
        # Standard ReAct prompt format
        template = SYSTEM_PROMPT + """

You have access to the following tools:

{tools}

To use a tool, please use the following format:

Thought: Do I need to use a tool? Yes
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)

If you have completed your answer, or do not need to use any tool, you MUST use the following format:

Thought: Do I need to use a tool? No
Final Answer: [your final answer here, strictly structured in the format of Summary, Key Metrics, Insights, Recommendation]

CRITICAL: Every final reply to the user MUST start with 'Final Answer:'. If you do not prefix your final reply with 'Final Answer:', the parser will fail.

Let's begin!

Question: {input}
Thought: {agent_scratchpad}"""

        prompt = PromptTemplate.from_template(template)
        prompt = prompt.partial(database_schemas=schemas)
        
        # 3. Create and execute ReAct Agent
        agent = create_react_agent(llm, tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )
        
        # Inject chat history context into input if available
        chat_history = load_chat_history(session_id)
        history_context = ""
        if chat_history:
            history_context = "Previous Conversation History:\n"
            for m in chat_history[-5:]: # last 5 messages for context
                role_str = "User" if m["role"] == "user" else "Assistant"
                history_context += f"{role_str}: {m['content']}\n"
            history_context += "\nNew Question: "
            
        full_input = f"{history_context}{query}"
        
        # Execute agent
        result = agent_executor.invoke({"input": full_input})
        output_text = result.get("output", "I apologize, but I could not formulate a response.")
        
        # 4. Extract Recharts configuration JSON from text (if any) and clean the text
        clean_text, parsed_charts = extract_charts_from_text(output_text)
        
        # Convert dict charts to ChartData models
        charts_models = []
        for chart in parsed_charts:
            try:
                charts_models.append(
                    ChartData(
                        type=chart.get("type", "bar"),
                        title=chart.get("title", "Data Visualization"),
                        data=chart.get("data", []),
                        xAxisKey=chart.get("xAxisKey", ""),
                        yAxisKeys=chart.get("yAxisKeys", []),
                        colors=chart.get("colors")
                    )
                )
            except Exception as e:
                print(f"Error casting chart to model: {e}")
                
        # 5. Save user message and clean assistant message to history
        save_chat_message(session_id, "user", query)
        save_chat_message(session_id, "assistant", clean_text, charts=parsed_charts)
        
        execution_time = time.time() - start_time
        log_llm_interaction(
            query=query,
            session_id=session_id,
            response_text=clean_text,
            latency=execution_time,
            charts_count=len(charts_models),
            model_name=LLM_MODEL,
            status="SUCCESS"
        )
        
        return ChatResponse(
            response=clean_text,
            session_id=session_id,
            charts=charts_models
        )
    except Exception as e:
        execution_time = time.time() - start_time
        log_llm_interaction(
            query=query,
            session_id=session_id,
            response_text="",
            latency=execution_time,
            charts_count=0,
            model_name=LLM_MODEL,
            status="ERROR",
            error_message=str(e)
        )
        raise e

