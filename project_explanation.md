# 🚀 InsightAI — Complete Project Explanation

## What is InsightAI?

**InsightAI** is a **full-stack AI-powered Business Analytics Assistant** that allows users to analyze both **structured data (CSV files / SQL databases)** and **unstructured documents (PDFs)** using **natural language**. Instead of writing SQL queries or manually reading documents, users simply ask questions in plain English like *"Which branch had the highest revenue?"* or *"What are the candidate's skills?"* — and InsightAI's AI agent figures out how to answer, generates insights, charts, and even investigates root causes of business problems.

> [!IMPORTANT]
> **One-line pitch for your presentation:**
> *"InsightAI is an AI-powered business intelligence workspace that lets you upload CSVs and PDFs, then ask questions in natural language — it uses an LLM agent with tools to query databases, search documents, generate charts, and even perform automated root-cause analysis."*

---

## 🏗️ High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend (React + Vite)"]
        Landing["Landing Page"]
        Dashboard["Dashboard"]
        Analytics["CSV Analytics"]
        Documents["PDF Documents"]
        RCAPage["RCA Agent"]
        APIUsage["API Usage / MLflow"]
        ChatWindow["Chat Window"]
        Charts["Recharts Visualizations"]
    end

    subgraph Backend["Backend (FastAPI + Python)"]
        AppEntry["app.py (FastAPI Entry)"]
        
        subgraph Routes["API Routes"]
            ChatRoutes["/api/chat"]
            CSVRoutes["/api/csv"]
            PDFRoutes["/api/pdf"]
            MLflowRoutes["/api/mlflow"]
            RCARoutes["/api/rca"]
        end

        subgraph Services["Core Services"]
            LLMService["LLM Service (LangChain Agent)"]
            CSVService["CSV Service"]
            PDFService["PDF Service"]
            ChartService["Chart Extraction"]
            MLflowService["MLflow Tracking"]
            ReportService["Report Generator"]
            CloudinaryService["Cloudinary Upload"]
        end

        subgraph AgentTools["LangChain Agent Tools"]
            SalesTool["execute_sales_query"]
            InventoryTool["execute_inventory_query"]
            PromotionTool["execute_promotion_query"]
            SchemaTool["get_db_schema"]
            PDFSearchTool["search_pdf_documents"]
        end

        subgraph RAGPipeline["RAG Pipeline"]
            Loader["PDF Loader (PyMuPDF)"]
            Splitter["Text Splitter"]
            Embeddings["HuggingFace Embeddings"]
            VectorDB["ChromaDB Vector Store"]
        end

        subgraph RCAEngine["RCA Engine"]
            RCAAgent["RCA Agent (Orchestrator)"]
            RCAAnalysis["Numerical Analysis"]
            RCAReasonerMod["LLM Reasoner (Optional)"]
            WebResearch["Web Research (DuckDuckGo)"]
        end
    end

    subgraph ExternalServices["External Services / Databases"]
        Groq["Groq LLM API"]
        NeonDB["Neon PostgreSQL (Cloud DB)"]
        ChromaCloud["ChromaDB Cloud"]
        Cloudinary["Cloudinary (File Storage)"]
        MLflowDB["MLflow (SQLite Tracking)"]
        DuckDuckGo["DuckDuckGo (Web Search)"]
    end

    Frontend -->|HTTP/REST| Backend
    LLMService --> Groq
    SalesTool --> NeonDB
    VectorDB --> ChromaCloud
    PDFService --> Cloudinary
    CSVService --> Cloudinary
    MLflowService --> MLflowDB
    WebResearch --> DuckDuckGo
    LLMService --> AgentTools
    PDFSearchTool --> VectorDB
```

---

## 🧰 Complete Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend Framework** | React.js + Vite | Fast SPA with HMR |
| **Styling** | Tailwind CSS v4 | Utility-first CSS |
| **Charts** | Recharts | Bar, Line, Area, Pie, Scatter plots |
| **Markdown Rendering** | React Markdown | Rich formatted AI responses |
| **HTTP Client** | Axios | API communication |
| **Backend Framework** | FastAPI + Uvicorn | Async Python API server |
| **AI/Agent Framework** | LangChain Classic | Tool-calling agent with multi-tool dispatch |
| **LLM Provider** | Groq API | Runs `openai/gpt-oss-20b` or `llama-3.3-70b-versatile` |
| **Relational Database** | Neon PostgreSQL (cloud) / SQLite (local) | Stores uploaded CSV data |
| **Vector Database** | ChromaDB (Cloud or Local) | Stores PDF embeddings for RAG search |
| **Embedding Model** | `sentence-transformers/all-MiniLM-L6-v2` | Converts text → 384-dim vectors (runs locally) |
| **PDF Processing** | PyMuPDF (fitz) | Extracts text from PDFs |
| **File Storage** | Cloudinary | Cloud backup of uploaded CSVs and PDFs |
| **MLOps Tracking** | MLflow | Tracks LLM latency, queries, responses |
| **Deployment** | Docker / Vercel (frontend) / Render or Railway (backend) | Production hosting |

---

## 📂 Project Folder Structure

```
InsightAI/
├── frontend/                          # React + Vite Frontend
│   ├── src/
│   │   ├── App.jsx                    # Router: Landing → Workspace
│   │   ├── main.jsx                   # React entry point
│   │   ├── api/                       # Axios API client functions
│   │   ├── components/
│   │   │   ├── ChatWindow.jsx         # Main chat interface
│   │   │   ├── Charts.jsx             # Recharts dynamic visualizations
│   │   │   ├── UploadCSV.jsx          # CSV upload + profile viewer
│   │   │   ├── UploadPDF.jsx          # PDF upload + management
│   │   │   ├── Navbar.jsx             # Top navigation bar
│   │   │   ├── Sidebar.jsx            # Left sidebar navigation
│   │   │   ├── History.jsx            # Chat session history
│   │   │   └── landing/              # Landing page components
│   │   └── pages/
│   │       ├── Landing.jsx            # Marketing/intro landing page
│   │       ├── Dashboard.jsx          # Main workspace dashboard
│   │       ├── Analytics.jsx          # CSV Analytics workspace
│   │       ├── Documents.jsx          # PDF Document workspace
│   │       ├── RCAAgent.jsx           # Root Cause Analysis page
│   │       └── ApiUsage.jsx           # MLflow metrics dashboard
│   ├── vite.config.js
│   └── package.json
│
├── backend/                           # FastAPI Python Backend
│   ├── app.py                         # FastAPI app entry + CORS + router registration
│   ├── config.py                      # All env vars, paths, API keys
│   ├── database.py                    # SQLAlchemy engine, schema inspection, SQL execution
│   ├── models.py                      # Pydantic response models
│   │
│   ├── routes/                        # API endpoint definitions
│   │   ├── chat_routes.py             # POST /api/chat, GET history, report download
│   │   ├── csv_routes.py              # POST /api/csv/upload, GET/DELETE tables
│   │   ├── pdf_routes.py              # POST /api/pdf/upload, GET/DELETE PDFs
│   │   └── mlflow_routes.py           # GET /api/mlflow/summary, interactions
│   │
│   ├── services/                      # Business logic layer
│   │   ├── llm_service.py             # ⭐ Core: LangChain agent setup + execution
│   │   ├── csv_service.py             # CSV cleaning, profiling, DB save
│   │   ├── pdf_service.py             # PDF upload to Cloudinary + RAG indexing
│   │   ├── chart_service.py           # Extracts chart JSON from LLM response
│   │   ├── mlflow_service.py          # MLflow init, logging, metrics retrieval
│   │   ├── cloudinary_service.py      # Cloudinary file upload helper
│   │   └── report_service.py          # PDF report generation from chat history
│   │
│   ├── tools/                         # LangChain tools for the AI agent
│   │   ├── sales_tool.py              # get_db_schema + execute_sales_query
│   │   ├── inventory_tool.py          # execute_inventory_query
│   │   ├── promotion_tool.py          # execute_promotion_query
│   │   └── pdf_search_tool.py         # search_pdf_documents (RAG retrieval)
│   │
│   ├── rag/                           # RAG (Retrieval-Augmented Generation) pipeline
│   │   ├── loader.py                  # PyMuPDF text extraction from PDF bytes
│   │   ├── splitter.py                # RecursiveCharacterTextSplitter (1000 chars, 200 overlap)
│   │   ├── embeddings.py              # HuggingFace all-MiniLM-L6-v2 embeddings
│   │   ├── vectordb.py                # ChromaDB client (Cloud/Local) + document storage
│   │   └── retriever.py               # Similarity search (top-k retrieval)
│   │
│   ├── rca/                           # Root Cause Analysis engine
│   │   ├── agent.py                   # ⭐ RCA orchestrator (main analyze function)
│   │   ├── analysis.py                # Pure numerical analysis (no LLM)
│   │   ├── reasoner.py                # Optional LLM narrative generation
│   │   ├── web_research.py            # DuckDuckGo public guidance search
│   │   ├── adapter.py                 # Data adapter for RCA input
│   │   ├── schemas.py                 # RCA Pydantic models
│   │   ├── routes.py                  # POST /api/rca/analyze
│   │   └── tests/                     # Unit tests for RCA
│   │
│   ├── prompts/
│   │   └── system_prompt.py           # System prompt template for the LLM agent
│   │
│   └── utils/
│       ├── cleaning.py                # DataFrame cleaning utilities
│       ├── profiling.py               # Statistical profile generation
│       └── history.py                 # Chat history save/load (JSON/DB)
│
├── docker-compose.yml                 # Run full stack with one command
├── mlflow.db                          # MLflow SQLite tracking database
└── README.md                          # Project documentation
```

---

## 🔄 Complete Workflow — All 5 Major Flows

---

### 🟢 Workflow 1: CSV Upload & Database Ingestion

**User action:** Uploads a CSV file (e.g., `supermarket_sales.csv`) in the **Analytics** tab.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as React Frontend
    participant API as FastAPI Backend
    participant Cloudinary
    participant Pandas
    participant NeonDB as Neon PostgreSQL

    User->>Frontend: Selects CSV file & clicks Upload
    Frontend->>API: POST /api/csv/upload (multipart file)
    API->>Cloudinary: Upload original CSV (raw backup)
    Cloudinary-->>API: Returns secure URL
    API->>Pandas: pd.read_csv() → DataFrame
    API->>Pandas: clean_dataset() → handle nulls, types, duplicates
    API->>NeonDB: df.to_sql() → creates/replaces table
    API->>API: generate_profile() → stats (rows, columns, types, nulls)
    API-->>Frontend: Returns TableProfile (name, row_count, columns, stats)
    Frontend->>User: Shows table profile card with stats
```

**What happens step by step:**
1. Frontend sends the CSV file to `POST /api/csv/upload`
2. [csv_service.py](file:///c:/projects/InsightAI/backend/services/csv_service.py) handles everything:
   - Uploads original file to **Cloudinary** for cloud backup
   - Reads CSV using **Pandas** → creates a DataFrame
   - Cleans the data (via [cleaning.py](file:///c:/projects/InsightAI/backend/utils/cleaning.py)) — handles nulls, duplicates, type conversions
   - Converts filename to a valid table name (e.g., `supermarket_sales`)
   - Saves cleaned data to **Neon PostgreSQL** using `df.to_sql()`
   - Generates a statistical profile (row count, column types, null counts, etc.)
3. Frontend displays the table profile card

---

### 🟡 Workflow 2: Natural Language Chat (The AI Agent)

**User action:** Types a question like *"Which branch had the highest gross income?"* in the chat.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as React ChatWindow
    participant API as FastAPI /api/chat
    participant LLMService as llm_service.py
    participant Agent as LangChain Agent
    participant Groq as Groq LLM API
    participant Tools as Agent Tools
    participant NeonDB as Neon PostgreSQL
    participant ChromaDB
    participant MLflow

    User->>Frontend: Types question in chat
    Frontend->>API: POST /api/chat {message, session_id}
    API->>LLMService: run_analytics_agent(query, session_id)
    
    Note over LLMService: Step 1: Initialize LLM
    LLMService->>Groq: Create ChatGroq (model, api_key, temp=0)
    
    Note over LLMService: Step 2: Build Prompt
    LLMService->>NeonDB: get_all_tables_schemas() → table schemas
    LLMService->>LLMService: Format SYSTEM_PROMPT with schemas + PDF list
    
    Note over LLMService: Step 3: Create Agent
    LLMService->>Agent: create_tool_calling_agent(llm, tools, prompt)
    LLMService->>Agent: AgentExecutor(agent, tools, max_iterations=10)
    
    Note over LLMService: Step 4: Load Chat History
    LLMService->>LLMService: load_chat_history(session_id) → last 6 messages
    
    Note over Agent: Step 5: Agent Reasoning Loop (ReAct)
    Agent->>Groq: Send prompt + question + history
    Groq-->>Agent: "I need to check the schema first"
    Agent->>Tools: Call get_db_schema()
    Tools->>NeonDB: Inspect all tables
    NeonDB-->>Tools: Schema + sample rows
    Tools-->>Agent: Schema text
    
    Agent->>Groq: "Now I know the schema, let me query"
    Groq-->>Agent: "Write SQL: SELECT Branch, SUM(gross_income)..."
    Agent->>Tools: Call execute_sales_query(SQL)
    Tools->>NeonDB: Execute SELECT query
    NeonDB-->>Tools: Query results
    Tools-->>Agent: Markdown table of results
    
    Agent->>Groq: "I have the results, let me format the answer"
    Groq-->>Agent: Final formatted response with chart JSON
    
    Note over LLMService: Step 6: Post-Processing
    LLMService->>LLMService: extract_charts_from_text() → separate chart JSON
    LLMService->>LLMService: save_chat_message() → persist to history
    LLMService->>MLflow: log_llm_interaction() → latency, query, response
    
    LLMService-->>API: ChatResponse {response, charts, session_id}
    API-->>Frontend: JSON response
    Frontend->>User: Renders markdown + interactive Recharts charts
```

**The Agent's "Brain" — How It Decides What To Do:**

The LangChain agent uses a **Tool-Calling** pattern (similar to ReAct). Here's what happens inside:

1. **System Prompt** ([system_prompt.py](file:///c:/projects/InsightAI/backend/prompts/system_prompt.py)) tells the LLM:
   - "You are InsightAI, an AI Business Analytics Assistant"
   - Lists all available tools and when to use each
   - Provides the current database schemas and uploaded PDF list
   - Specifies the response format (Summary → Key Metrics → Insights → Recommendation → Charts)

2. **5 Tools Available to the Agent:**
   | Tool | What it does |
   |------|-------------|
   | `get_db_schema` | Returns all table schemas + sample rows from PostgreSQL |
   | `execute_sales_query` | Runs a SELECT SQL query on sales/transaction tables |
   | `execute_inventory_query` | Runs a SELECT SQL query on inventory tables |
   | `execute_promotion_query` | Runs a SELECT SQL query on promotion tables |
   | `search_pdf_documents` | Searches PDFs via RAG (vector similarity search) |

3. **The Agent Loop** (up to 10 iterations):
   - LLM reads the question → decides which tool to call
   - Calls the tool → gets the result
   - Decides if it needs more info → calls another tool (or stops)
   - Generates the final formatted answer with optional chart JSON

4. **Chart Extraction:** The LLM can include a JSON code block in its response with chart configuration. The [chart_service.py](file:///c:/projects/InsightAI/backend/services/chart_service.py) extracts this JSON and sends it separately so the frontend renders interactive **Recharts** visualizations.

---

### 🔵 Workflow 3: PDF Upload & RAG (Retrieval-Augmented Generation)

**User action:** Uploads a PDF document in the **Documents** tab.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as React Frontend
    participant API as FastAPI /api/pdf
    participant PDFService as pdf_service.py
    participant Cloudinary
    participant PyMuPDF as PyMuPDF (fitz)
    participant Splitter as Text Splitter
    participant HF as HuggingFace Embeddings
    participant ChromaDB

    User->>Frontend: Uploads PDF file
    Frontend->>API: POST /api/pdf/upload (file bytes)
    
    Note over PDFService: Step 1: Cloud Backup
    API->>PDFService: process_pdf_upload(bytes, filename)
    PDFService->>Cloudinary: Upload PDF as 'image' type (inline-viewable)
    Cloudinary-->>PDFService: Returns secure_url + view_url
    
    Note over PDFService: Step 2: Text Extraction
    PDFService->>PyMuPDF: extract_text_from_bytes(file_bytes)
    PyMuPDF-->>PDFService: Full text (handles scanned pages gracefully)
    
    Note over PDFService: Step 3: Chunking
    PDFService->>Splitter: split_document_text(text, chunk_size=1000, overlap=200)
    Splitter-->>PDFService: List of Document chunks with metadata
    
    Note over PDFService: Step 4: Embedding + Storage
    PDFService->>HF: Generate 384-dim vectors for each chunk
    PDFService->>ChromaDB: add_documents_to_db(chunks)
    ChromaDB-->>PDFService: Stored in vector collection
    
    PDFService-->>API: {filename, stats, view_url, download_url}
    API-->>Frontend: PDF card with view/download links
```

**The RAG Pipeline in detail:**

1. **[loader.py](file:///c:/projects/InsightAI/backend/rag/loader.py)** — Uses **PyMuPDF** to extract text from PDF bytes in-memory (no disk write needed). If a page is scanned/empty, it adds a placeholder instead of failing.

2. **[splitter.py](file:///c:/projects/InsightAI/backend/rag/splitter.py)** — Uses LangChain's `RecursiveCharacterTextSplitter` to break text into **1000-character chunks** with **200-character overlap**. This overlap ensures context isn't lost at chunk boundaries.

3. **[embeddings.py](file:///c:/projects/InsightAI/backend/rag/embeddings.py)** — Uses **HuggingFace `all-MiniLM-L6-v2`** model to convert each text chunk into a **384-dimensional vector**. This runs **locally** (no API call needed).

4. **[vectordb.py](file:///c:/projects/InsightAI/backend/rag/vectordb.py)** — Stores the vectors in **ChromaDB** (supports 3 modes: Chroma Cloud, Remote HTTP, or Local persistent storage).

**When the user later asks a question about a PDF:**
- The agent calls `search_pdf_documents(query)`
- The query is embedded into a vector using the same HuggingFace model
- ChromaDB finds the **top 5 most similar chunks** via cosine similarity
- Those chunks are returned to the LLM as context
- The LLM generates a grounded answer based on the retrieved chunks

---

### 🔴 Workflow 4: Root Cause Analysis (RCA) Agent

**User action:** Selects a dataset and asks *"Why did sales decrease in March?"* in the **RCA Agent** tab.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as React RCAAgent
    participant API as FastAPI /api/rca/analyze
    participant RCAAgent as rca/agent.py
    participant Analysis as rca/analysis.py
    participant Reasoner as rca/reasoner.py
    participant WebSearch as rca/web_research.py
    participant DuckDuckGo

    User->>Frontend: Selects dataset + types question
    Frontend->>API: POST /api/rca/analyze {table, question}
    API->>RCAAgent: analyze(df, question)
    
    Note over RCAAgent: Step 1: Detect Metric
    RCAAgent->>Analysis: detect_metric(df, question)
    Analysis-->>RCAAgent: "sales" (matched from question)
    
    Note over RCAAgent: Step 2: Extract Scope Filters
    RCAAgent->>Analysis: extract_scope_filters(df, question, "sales")
    Analysis-->>RCAAgent: {product_line: ["Fashion"]} (if mentioned)
    
    Note over RCAAgent: Step 3: Check Question Type
    RCAAgent->>Analysis: is_ranking_question(question)?
    
    alt Ranking Question (e.g., "highest", "top")
        RCAAgent->>Analysis: ranking(df, metric, dimension)
        Analysis-->>RCAAgent: Top/bottom entities by metric
    else Time-Based Analysis
        Note over RCAAgent: Step 4: Find Date Column
        RCAAgent->>Analysis: find_date_column(df)
        Analysis-->>RCAAgent: "Date" column found
        
        Note over RCAAgent: Step 5: Build Comparison Periods
        RCAAgent->>Analysis: comparison_periods(df, date_col, question)
        Analysis-->>RCAAgent: March 2019 vs February 2019
        
        Note over RCAAgent: Step 6: Calculate Performance Change
        RCAAgent->>Analysis: performance(metric, comparison)
        Analysis-->>RCAAgent: {direction: "decrease", percentage_change: -15.2%}
        
        Note over RCAAgent: Step 7: Find Contributors
        RCAAgent->>Analysis: contributors(current, previous, metric, dimension)
        Analysis-->>RCAAgent: Top 3 declining dimensions with contribution %
        
        Note over RCAAgent: Step 8: Find Driver Findings
        RCAAgent->>Analysis: driver_findings(current, previous, dimension, entity)
        Analysis-->>RCAAgent: Inventory/price/quantity changes per contributor
    end
    
    Note over RCAAgent: Step 9: Web Research (Optional)
    RCAAgent->>WebSearch: build_recommendations(question, result)
    WebSearch->>DuckDuckGo: Search public best practices
    DuckDuckGo-->>WebSearch: Top 3 relevant articles
    WebSearch-->>RCAAgent: Recommendations with source URLs
    
    Note over RCAAgent: Step 10: LLM Narrative (Optional)
    RCAAgent->>Reasoner: explain(question, result)
    Reasoner-->>RCAAgent: Human-readable narrative (if enabled)
    
    RCAAgent-->>API: Full RCA result
    API-->>Frontend: JSON with performance_change, root_causes, evidence, recommendations
    Frontend->>User: Renders RCA dashboard with findings
```

**What makes the RCA engine special:**

1. **It's deterministic** — The core analysis in [analysis.py](file:///c:/projects/InsightAI/backend/rca/analysis.py) is **pure numerical computation** (Pandas). No LLM is needed for the actual root-cause detection.

2. **Evidence-first approach:**
   - **Observed facts** = verified numerical changes from the data
   - **Possible causes** = data-supported hypotheses, explicitly labeled as "not proof of causation"
   - **Confidence levels** = "High" or "Medium" based on contribution percentage

3. **Key analysis functions:**
   | Function | What it does |
   |----------|-------------|
   | `detect_metric()` | Identifies which column the user is asking about (sales, revenue, profit, etc.) |
   | `extract_scope_filters()` | Detects categorical values mentioned in the question (e.g., "Fashion", "Branch A") |
   | `comparison_periods()` | Builds month-over-month comparison from the date column |
   | `performance()` | Calculates the overall metric change (direction, percentage, absolute) |
   | `contributors()` | Identifies which dimensions (product, branch, city) drove the decline |
   | `driver_findings()` | For each contributor, checks what operational metrics changed (inventory, price, quantity) |

4. **Optional enrichments** (don't affect the core numbers):
   - **LLM Narrative** ([reasoner.py](file:///c:/projects/InsightAI/backend/rca/reasoner.py)) — Summarizes the analysis in ≤120 words
   - **Web Research** ([web_research.py](file:///c:/projects/InsightAI/backend/rca/web_research.py)) — Searches DuckDuckGo for best-practice recommendations

---

### 🟣 Workflow 5: MLflow Observability & Tracking

**Automatic:** Every chat interaction is tracked in MLflow.

```mermaid
sequenceDiagram
    participant Agent as LLM Agent
    participant MLflowService as mlflow_service.py
    participant MLflowDB as SQLite (mlflow.db)
    participant ArtifactStore as mlflow/artifacts/

    Agent->>MLflowService: log_llm_interaction(query, response, latency, ...)
    
    Note over MLflowService: Creates a new MLflow Run
    MLflowService->>MLflowDB: Log Parameters (session_id, model_name, status)
    MLflowService->>MLflowDB: Log Metrics (latency_seconds, query_length, response_length, charts_count)
    MLflowService->>MLflowDB: Log Tags (service, agent_type, query_preview)
    
    Note over MLflowService: Save Artifacts
    MLflowService->>ArtifactStore: Save user_query.txt
    MLflowService->>ArtifactStore: Save agent_response.txt
    MLflowService->>ArtifactStore: Save interaction_meta.json
    
    MLflowService-->>Agent: Logging complete
```

**What gets tracked per interaction:**
| Type | Data |
|------|------|
| **Parameters** | session_id, model_name, status (SUCCESS/ERROR) |
| **Metrics** | latency_seconds, query_length, response_length, charts_count |
| **Tags** | service name, agent type, query preview |
| **Artifacts** | user_query.txt, agent_response.txt, interaction_meta.json |

The frontend's **API Usage** page ([ApiUsage.jsx](file:///c:/projects/InsightAI/frontend/src/pages/ApiUsage.jsx)) displays:
- Total runs, success rate, average/min/max latency
- Individual interaction history with expandable details

---

## 🖥️ Frontend Pages & Routing

```mermaid
graph LR
    Root["/"] --> Landing["Landing Page"]
    Workspace["/workspace"] --> Dashboard["Dashboard (index)"]
    Workspace --> Analytics["/workspace/analytics"]
    Workspace --> Documents["/workspace/documents"]
    Workspace --> RCA["/workspace/rca"]
    Workspace --> Usage["/workspace/usage"]
```

| Page | File | What it does |
|------|------|-------------|
| **Landing** | [Landing.jsx](file:///c:/projects/InsightAI/frontend/src/pages/Landing.jsx) | Marketing page, entry to workspace |
| **Dashboard** | [Dashboard.jsx](file:///c:/projects/InsightAI/frontend/src/pages/Dashboard.jsx) | Overview/welcome page |
| **Analytics** | [Analytics.jsx](file:///c:/projects/InsightAI/frontend/src/pages/Analytics.jsx) | CSV upload + chat + charts workspace |
| **Documents** | [Documents.jsx](file:///c:/projects/InsightAI/frontend/src/pages/Documents.jsx) | PDF upload + RAG search workspace |
| **RCA Agent** | [RCAAgent.jsx](file:///c:/projects/InsightAI/frontend/src/pages/RCAAgent.jsx) | Root Cause Analysis interface |
| **API Usage** | [ApiUsage.jsx](file:///c:/projects/InsightAI/frontend/src/pages/ApiUsage.jsx) | MLflow metrics dashboard |

---

## 🔑 Key Concepts You Should Know For Your Presentation

### 1. **LangChain Tool-Calling Agent**
The AI doesn't just generate text — it *reasons* about which tool to use. When you ask "What were total sales?", the LLM:
- First calls `get_db_schema()` to see what tables/columns exist
- Then writes and executes a SQL query via `execute_sales_query()`
- Finally formats the results into a human-readable answer

This is called the **ReAct** pattern (Reasoning + Acting).

### 2. **RAG (Retrieval-Augmented Generation)**
Instead of having the LLM memorize your documents, you:
- **Split** documents into chunks
- **Embed** each chunk into a vector (a list of 384 numbers)
- **Store** vectors in ChromaDB
- At query time, **retrieve** the most similar chunks
- **Augment** the LLM prompt with those chunks → **Generate** the answer

This prevents hallucination because the LLM answers from *your actual documents*.

### 3. **RCA (Root Cause Analysis)**
The RCA engine is **evidence-first**, meaning:
- It uses pure **Pandas numerical analysis** (no LLM) to detect metric changes
- It compares time periods (e.g., March vs February)
- It identifies which *dimensions* (product, branch, city) contributed most to the decline
- It checks *driver metrics* (inventory, price, quantity) to suggest possible causes
- Everything is labeled as "observed fact" or "possible cause" — never claimed as proof

### 4. **MLflow Tracking**
Every LLM call is logged:
- How long it took (latency)
- What the user asked
- What the AI responded
- Whether it succeeded or failed

This is the **MLOps** / **observability** aspect of the project.

---

## 🚀 How To Run Locally (Quick Reference)

```bash
# Terminal 1: Backend
cd InsightAI
python -m venv backend/venv
.\backend\venv\Scripts\activate      # Windows
pip install -r backend/requirements.txt
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd InsightAI/frontend
npm install
npm run dev

# Terminal 3: MLflow (optional)
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --port 5000
```

Then open `http://localhost:5173` in your browser.

---

## 📋 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/csv/upload` | Upload & ingest a CSV file |
| `GET` | `/api/csv/tables` | List all database tables |
| `GET` | `/api/csv/tables/{name}` | Get table profile/stats |
| `DELETE` | `/api/csv/tables/{name}` | Delete a table |
| `POST` | `/api/pdf/upload` | Upload & index a PDF for RAG |
| `GET` | `/api/pdf/files` | List uploaded PDFs |
| `DELETE` | `/api/pdf/files/{name}` | Delete PDF + its embeddings |
| `POST` | `/api/chat` | Send a message to the AI agent |
| `GET` | `/api/chat/sessions` | List chat sessions |
| `GET` | `/api/chat/history/{id}` | Get session messages |
| `DELETE` | `/api/chat/history/{id}` | Delete a session |
| `GET` | `/api/chat/report/{id}` | Download session as PDF report |
| `POST` | `/api/rca/analyze` | Run Root Cause Analysis |
| `GET` | `/api/mlflow/summary` | MLflow tracking metrics summary |
| `GET` | `/api/mlflow/interactions` | Recent tracked interactions |
| `GET` | `/api/health` | Health check |

---

## 🎯 Summary for Your Presentation

> **InsightAI** combines **five powerful capabilities** into one workspace:
>
> 1. **CSV Analytics** — Upload business data, automatically clean and store in a cloud database
> 2. **AI Chat Agent** — Ask questions in natural language, the AI writes SQL queries and generates charts
> 3. **PDF Document Intelligence** — Upload documents, search them semantically using RAG
> 4. **Root Cause Analysis** — Automatically investigate business declines with evidence-based findings
> 5. **MLflow Observability** — Track every AI interaction for monitoring and debugging
>
> Built with a modern stack: **React + Vite** (frontend), **FastAPI + LangChain** (backend), **Groq LLMs** (AI), **Neon PostgreSQL** (structured data), **ChromaDB** (vector search), **Cloudinary** (file storage), and **MLflow** (tracking).
