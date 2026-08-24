# 🚀 InsightAI - AI Business Analytics Assistant

**InsightAI** is an intelligent business analytics workspace for analysing **structured business data (CSV / PostgreSQL)** and **unstructured documents (PDF)** with natural language. It includes conversational analytics, semantic document search, MLflow observability, and an evidence-first Root Cause Analysis (RCA) agent.

## ✨ Features

- **Analytics workspace:** upload, profile, and query CSV datasets.
- **Document intelligence:** index PDFs and retrieve grounded answers with RAG.
- **Root Cause Analysis agent:** investigate a business change (for example, “Why did sales decrease in July?”), quantify contributor impact, separate observed facts from possible drivers, and provide evidence-based next actions.
- **Interactive charts and reporting:** generated visualizations and exportable conversation reports.
- **MLflow observability:** track inference latency, request metadata, and generated artifacts.
- **Responsive UI:** landing page plus desktop and mobile workspace navigation.

---

## 🛠️ Tech Stack

### **Frontend**
* **Core Framework:** React.js (built with Vite)
* **Styling:** Tailwind CSS v4
* **UI Components & Icons:** Lucide React
* **Data Visualization:** Recharts (Dynamic Bar, Line, Area, Pie & Scatter Plots)
* **Content Rendering:** React Markdown (with custom typography & styled code/table blocks)
* **HTTP Client:** Axios
* **Production Deployment:** Vercel / Nginx Alpine Docker Container

### **Backend**
* **Framework:** FastAPI + Uvicorn Async Server
* **Agentic Framework:** LangChain Classic (`create_tool_calling_agent` with multi-tool dispatch)
* **LLM Provider:** Groq (`openai/gpt-oss-20b` or `llama-3.3-70b-versatile` for high-speed agentic reasoning)
* **Relational Database:** Neon Tech (Serverless PostgreSQL) + SQLAlchemy + Pandas (direct tabular processing)
* **Vector Store & RAG:** ChromaDB (Cloud / Local Persistent Vector Store)
* **File Storage:** Cloudinary (Automatic cloud backup for uploaded original CSVs & PDFs)
* **Embedding Model:** HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
* **Document Processing:** PyMuPDF (`fitz`) with automatic scanned page fallback handling
* **Production Deployment:** Render / Docker Container

### **MLOps & Tracking**
* **MLflow:** Tracking server for LLM latency, user query logging, charts count, and response artifact storage.

### **RCA agent**
* **Evidence first:** `POST /api/rca/analyze` uses uploaded CSV data through a read-only adapter; it does not alter the source dataset.
* **Deterministic analysis:** detects an applicable metric and time period, identifies high-impact contributors, and labels confidence as evidence strength rather than statistical probability.
* **Optional enrichment:** an LLM may write a short evidence-bound narrative, and public guidance can be added to recommendations. Neither changes the numerical root-cause result.

---

## 🐳 Docker Deployment (Optimal Multi-Stage with Caching)

### **1. Run Entire Stack with Docker Compose**
```bash
docker-compose up --build
```
* **Frontend:** `http://localhost:5173`
* **Backend:** `http://localhost:8000`

Stop the stack with `docker-compose down`. Local uploads, Chroma data, SQLite data, and MLflow artifacts are mounted through the volumes declared in `docker-compose.yml`.

---

### **2. Build & Run Backend Docker Image Separately**
```bash
# Build with Docker layer caching
docker build -t insightai-backend -f backend/Dockerfile .

# Run container (injecting .env file)
docker run -p 8000:8000 --env-file backend/.env insightai-backend
```

---

### **3. Build & Run Frontend Docker Image Separately**
```bash
# Build multi-stage Nginx image (pass your backend API URL if deployed)
docker build -t insightai-frontend --build-arg VITE_API_URL=http://localhost:8000 ./frontend

# Run container
docker run -p 5173:80 insightai-frontend
```

---

## ☁️ Cloud Deployment Guide

### **A. Backend Deployment on Render**

1. Go to [Render Dashboard](https://dashboard.render.com/) ➔ **New Web Service**.
2. Connect your GitHub repository.
3. Choose **Docker** environment (or Native Python environment using `render.yaml` Blueprint).
   * **Root Directory:** `.`
   * **Dockerfile Path:** `backend/Dockerfile` (or build command: `pip install -r backend/requirements.txt`, start command: `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`)
   * **Health Check Path:** `/api/health`
4. Add the following **Environment Variables** in Render:
   * `DATABASE_URL`: Your Neon PostgreSQL connection string (`postgresql://neondb_owner:...@ep-...neon.tech/neondb?sslmode=require`)
   * `GROQ_API_KEY`: Your Groq API key
   * `CLOUDINARY_CLOUD_NAME`: Your Cloudinary cloud name
   * `CLOUDINARY_API_KEY`: Your Cloudinary API key
   * `CLOUDINARY_API_SECRET`: Your Cloudinary API secret
   * `CHROMA_API_KEY`: Your Chroma Cloud API key (if using Chroma Cloud)
   * `CHROMA_TENANT`: Your Chroma Tenant ID
   * `CHROMA_DATABASE`: `InsightAI`
   * `CHROMA_CLOUD_HOST`: `api.trychroma.com`
5. Click **Deploy**. Note your Render URL (e.g. `https://insightai-backend.onrender.com`).

---

### **B. Frontend Deployment on Vercel**

1. Go to [Vercel Dashboard](https://vercel.com/) ➔ **Add New Project**.
2. Import your GitHub repository.
3. Set **Root Directory** to `frontend`.
4. Framework Preset: **Vite**.
5. In **Environment Variables**, add:
   * `VITE_API_URL`: Your deployed Render backend URL (e.g. `https://insightai-backend.onrender.com` without trailing slash).
6. Click **Deploy**. Vercel will automatically build the project and handle SPA routing via `vercel.json`.

### **C. Backend deployment on Railway**

The repository includes [railway.toml](railway.toml), configured to build [backend/Dockerfile](backend/Dockerfile) and use `/api/health` as its health check.

1. Create a Railway project and deploy this GitHub repository.
2. Railway detects `railway.toml`; set the service's root directory to the repository root.
3. Add the same backend environment variables listed for Render.
4. Set `CORS_ORIGINS` to include the deployed frontend URL, for example `https://your-app.vercel.app`.
5. If you need persistent local uploads, chat history, or MLflow data on Railway, mount a volume and set `APP_DATA_DIR` to its mount path (for example `/app/data`). Managed Neon, Chroma Cloud, and Cloudinary are recommended for production persistence.

### **Deployment checklist**

- Set `VITE_API_URL` to the public backend URL when building/deploying the frontend.
- Set `CORS_ORIGINS` to the exact frontend origin(s), comma separated.
- Never commit `backend/.env` or provider API keys.
- Confirm the backend health endpoint at `https://your-backend.example/api/health` before connecting the frontend.

---

## 💻 Local Development Setup

### **1. Clone Repository**

Use whichever Git provider authentication method you have configured.

**HTTPS (works everywhere):**
```bash
git clone https://github.com/yasinshaikh9030/InsightAI.git
cd InsightAI
```

**SSH (recommended after adding an SSH key to GitHub):**
```bash
git clone git@github.com:yasinshaikh9030/InsightAI.git
cd InsightAI
```

**GitHub CLI:**
```bash
gh repo clone yasinshaikh9030/InsightAI
cd InsightAI
```

To download without Git, use GitHub’s **Code → Download ZIP**, extract the archive, and open the extracted `InsightAI` directory in your terminal or editor.

### **2. Backend Setup**
```bash
python -m venv backend/venv
# Windows:
.\backend\venv\Scripts\activate
# Linux/macOS:
source backend/venv/bin/activate

pip install -r backend/requirements.txt
```
Create `backend/.env` from `backend/.env.example`, then provide your `GROQ_API_KEY`, `DATABASE_URL`, Cloudinary, and (if used) Chroma Cloud credentials.

```bash
# macOS/Linux
cp backend/.env.example backend/.env

# PowerShell
Copy-Item backend/.env.example backend/.env
```

For RCA, the baseline numerical analysis works without an LLM. The optional controls are:

```env
RCA_ENABLE_LLM=false
RCA_LLM_API_KEY=
RCA_LLM_MODEL=
RCA_ENABLE_WEB_RESEARCH=true
RCA_WEB_SEARCH_TIMEOUT=4
```

### **3. Start Services**
```bash
# Terminal 1: Start Backend API
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Start Frontend Web App
cd frontend
npm install
npm run dev

# Terminal 3: Start MLflow Tracking Server
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --port 5000
```

Open the app at `http://localhost:5173`, upload a CSV in **CSV Analytics**, then select **RCA Agent** to investigate it. The API docs are available at `http://localhost:8000/docs`.

### **4. Run RCA tests**

```bash
python -m unittest discover -s backend/rca/tests
```

---

## 🤝 Open for Collaboration

We welcome feedback, suggestions, and contributions! Feel free to open an issue or submit a pull request to help improve **InsightAI**.
