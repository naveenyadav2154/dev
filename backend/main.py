from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import os

from app.api.routes import router as transactions_router
from app.api.auth_routes import router as auth_router
from app.api.split_routes import router as split_router
from app.db.database import init_db

app = FastAPI(
    title="AI Personal Finance Agent",
    description="An AI-powered personal finance assistant that analyzes transactions, detects anomalies, and provides insights",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables on startup
@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()
    print("Database initialized")

# Mount static files from frontend directory
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Include routers
app.include_router(auth_router, prefix="/api/auth")
app.include_router(transactions_router, prefix="/api")
app.include_router(split_router, prefix="/api")


@app.get("/")
def root():
    """Serve the main UI"""
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
