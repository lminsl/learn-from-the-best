"""
FastAPI main application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from .api import figures, chat

load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Learn From The Best API",
    description="API for chatting with historical and modern figures",
    version="0.1.0"
)

# Configure CORS
origins = os.getenv("API_CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(figures.router, prefix="/api", tags=["figures"])
app.include_router(chat.router, prefix="/api", tags=["chat"])


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Learn From The Best API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))

    uvicorn.run(app, host=host, port=port)
