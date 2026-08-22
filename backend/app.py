from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.csv_routes import router as csv_router
from backend.routes.pdf_routes import router as pdf_router
from backend.routes.chat_routes import router as chat_router

app = FastAPI(
    title="InsightAI API",
    description="Business Intelligence Agent and RAG PDF Search Assistant",
    version="1.0.0"
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all origins. Can be restricted to client URL in prod.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(csv_router)
app.include_router(pdf_router)
app.include_router(chat_router)

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "InsightAI API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
