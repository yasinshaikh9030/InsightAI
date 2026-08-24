import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.csv_routes import router as csv_router
from backend.routes.pdf_routes import router as pdf_router
from backend.routes.chat_routes import router as chat_router
from backend.routes.mlflow_routes import router as mlflow_router
from backend.rca.routes import router as rca_router

app = FastAPI(
    title="InsightAI API",
    description="Business Intelligence Agent and RAG PDF Search Assistant",
    version="1.0.0"
)

# Allow all origins for seamless local dev on any port and cloud deployments
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://insigh-ai.vercel.app",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(csv_router)
app.include_router(pdf_router)
app.include_router(chat_router)
app.include_router(mlflow_router)
app.include_router(rca_router)

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "InsightAI API",
        "version": "1.0.0"
    }


@app.get("/", tags=["Service"])
async def service_home():
    """Simple landing response for the public API domain."""
    return {
        "service": "InsightAI API",
        "status": "online",
        "health": "/api/health",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("backend.app:app", host="0.0.0.0", port=port, reload=True)
