# 🚀 InsightAI - AI Business Analytics Assistant

**InsightAI** is an intelligent, agentic business analytics platform designed to analyze both **structured business data (CSVs / Neon PostgreSQL)** and **unstructured documentation (PDFs)** using natural language. Powered by the **Groq Llama 3.3 / GPT OSS** model, LangChain Tool Calling agents, Cloudinary storage, and ChromaDB vector store, InsightAI delivers accurate calculations, interactive chart visualizations, and semantic document search.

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

---

## 🐳 Docker Deployment (Optimal Multi-Stage with Caching)

### **1. Run Entire Stack with Docker Compose**
```bash
docker-compose up --build
```
* **Frontend:** `http://localhost:5173`
* **Backend:** `http://localhost:8000`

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

---

## 💻 Local Development Setup

### **1. Clone Repository**
```bash
git clone https://github.com/your-username/InsightAI.git
cd InsightAI
```

### **2. Backend Setup**
```bash
python -m venv backend/venv
# Windows:
.\backend\venv\Scripts\activate
# Linux/macOS:
source backend/venv/bin/activate

pip install -r backend/requirements.txt
```
Create `backend/.env` with your `GROQ_API_KEY`, `DATABASE_URL`, and `CLOUDINARY` credentials.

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

---

## 🤝 Open for Collaboration

We welcome feedback, suggestions, and contributions! Feel free to open an issue or submit a pull request to help improve **InsightAI**.
