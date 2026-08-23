import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.csv_routes import router as csv_router
from backend.routes.pdf_routes import router as pdf_router
from backend.routes.chat_routes import router as chat_router
from backend.routes.mlflow_routes import router as mlflow_router

app = FastAPI(
    title="InsightAI API",
    description="Business Intelligence Agent and RAG PDF Search Assistant",
    version="1.0.0"
)

# Comma-separated origins are supplied through Railway's CORS_ORIGINS variable.
# The frontend does not use cookie authentication, so credentials are disabled.
cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(csv_router)
app.include_router(pdf_router)
app.include_router(chat_router)
app.include_router(mlflow_router)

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
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
