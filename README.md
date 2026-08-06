# 🚀 InsightAI - AI Business Analytics Assistant

**InsightAI** is an intelligent, agentic business analytics platform designed to analyze both **structured business data (CSVs/SQLite)** and **unstructured documentation (PDFs)** using natural language. Powered by the **Groq Llama 3.3 70B** model, LangChain ReAct agents, and local vector embeddings, InsightAI delivers accurate calculations, interactive chart visualizations, and semantic document search—100% locally for vector data.

---

## 🛠️ Tech Stack

### **Frontend**
* **Core Framework:** React.js (built with Vite)
* **Styling:** Tailwind CSS v4
* **UI Components & Icons:** Lucide React
* **Data Visualization:** Recharts (Dynamic Bar, Line, Area, Pie & Scatter Plots)
* **Content Rendering:** React Markdown (with custom typography & styled code/table blocks)
* **HTTP Client:** Axios

### **Backend**
* **Framework:** FastAPI + Uvicorn Async Server
* **Agentic Framework:** LangChain Classic (`create_react_agent` with ReAct pattern)
* **LLM Provider:** Groq (`llama-3.3-70b-versatile` for sub-second agentic reasoning)
* **Relational Database:** SQLite 3 + SQLAlchemy + Pandas (direct tabular processing with zero embedding costs)
* **Vector Store & RAG:** ChromaDB (Local Persistent Vector Store)
* **Embedding Model:** HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions, runs locally)
* **Document Processing:** PyMuPDF (`fitz`) with automatic scanned page fallback handling

### **MLOps & Tracking**
* **MLflow:** SQLite-backed tracking server for LLM usage monitoring, user query logging, latency metrics, and prompt/response artifact storage.

### **Utilities**
* `python-dotenv` (Environment variable management)
* `pydantic` v2 (Strict data models and payload validation)
* `tabulate` (Markdown table formatting)

---

## 📦 How to Clone and Setup the Project

Follow these simple steps to get InsightAI running locally on your computer:

### **1. Clone the Repository**
```bash
git clone https://github.com/your-username/InsightAI.git
cd InsightAI
```

---

### **2. Backend Setup**

#### **Step 2.1: Create & Activate Virtual Environment**
* **Windows (PowerShell):**
  ```powershell
  python -m venv backend/venv
  .\backend\venv\Scripts\activate
  ```
* **macOS / Linux:**
  ```bash
  python3 -m venv backend/venv
  source backend/venv/bin/activate
  ```

#### **Step 2.2: Install Backend Dependencies**
```bash
pip install -r backend/requirements.txt
```

#### **Step 2.3: Configure API Key (.env file)**
Create a file named `.env` inside the `backend/` directory:
```env
GROQ_API_KEY=your_groq_api_key_here
MLFLOW_TRACKING_URI=sqlite:///c:/Users/yasin/VSCODE/InsightAI/mlflow/mlflow.db
```
*(Get a free API key from [Groq Console](https://console.groq.com/))*

---

### **3. Frontend Setup**

Open a new terminal window in the project root directory and run:
```bash
cd frontend
npm install
```

---

### **4. Running the Application**

To run the full stack along with MLflow tracking, start each service in a separate terminal tab from the project root (`InsightAI/`):

#### **1️⃣ Start Backend Server:**
```bash
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```
*Backend API will run at:* `http://localhost:8000`

#### **2️⃣ Start Frontend Dev Server:**
```bash
cd frontend
npm run dev
```
*Frontend Web App will run at:* `http://localhost:5173`

#### **3️⃣ Start MLflow Tracking UI:**
```bash
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --port 5000
```
*or on Windows, simply double-click / run:* `.\run_mlflow.bat`

*MLflow Dashboard will run at:* `http://localhost:5000`

---

## 🤝 Open for Collaboration

We welcome feedback, suggestions, and contributions! Feel free to open an issue or submit a pull request to help improve **InsightAI**.

