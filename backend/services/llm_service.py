import os
import time
import logging
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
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

logger = logging.getLogger(__name__)

def get_llm() -> ChatGroq:
    """
    Initializes and returns the ChatGroq model.
    """
    from pathlib import Path
    from dotenv import load_dotenv
    base_dir = Path(__file__).resolve().parent.parent
    dotenv_path = base_dir / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path, override=True)

    api_key = os.getenv("GROQ_API_KEY") or GROQ_API_KEY
    model = os.getenv("LLM_MODEL") or LLM_MODEL or "openai/gpt-oss-20b"
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set. Please add it to your backend/.env file.")
    return ChatGroq(
        model=model,
        api_key=api_key,
        temperature=0.0
    )

def run_analytics_agent(query: str, session_id: str) -> ChatResponse:
    """
    Runs the Tool Calling Agent on the user's natural language query and logs usage to MLflow.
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
            "* Available Databases: Neon PostgreSQL (Sales/Inventory/Promotions), ChromaDB (RAG PDFs)\n\n"
            "### Insights\n"
            "I can run complex aggregations on your cloud business tables or search through vectorized files for semantic information.\n\n"
            "### Recommendation\n"
            "To start analysis:\n"
            "1. Upload a CSV file in the **CSV Analytics** tab to populate Neon PostgreSQL tables.\n"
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
        from backend.services.pdf_service import get_processed_pdfs
        schemas = get_all_tables_schemas()
        pdfs = get_processed_pdfs()
        if pdfs:
            pdf_list_str = "\n".join([f"- {p.get('filename', 'Unnamed')} ({p.get('stats', {}).get('chunk_count', 0)} chunks)" for p in pdfs])
        else:
            pdf_list_str = "No PDF documents uploaded yet."

        system_instruction = SYSTEM_PROMPT.format(
            database_schemas=schemas,
            uploaded_pdfs=pdf_list_str
        )
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=system_instruction),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad")
        ])
        
        # 3. Create and execute Tool Calling Agent
        agent = create_tool_calling_agent(llm, tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )
        
        # Inject chat history
        chat_history = load_chat_history(session_id)
        history_messages = []
        if chat_history:
            for m in chat_history[-6:]:
                if m.get("role") == "user":
                    history_messages.append(HumanMessage(content=m.get("content", "")))
                else:
                    history_messages.append(AIMessage(content=m.get("content", "")))
        
        # Execute agent
        result = agent_executor.invoke({
            "input": query,
            "chat_history": history_messages
        })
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
                logger.error(f"Error casting chart to model: {e}")
                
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
        logger.error(f"Agent execution failed: {e}")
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
