import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.auth import router as auth_router
from backend.routes.predict import router as predict_router
from backend.models.database import engine, Base
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="NPA Prediction API",
    description="Full-stack NPA (Non-Performing Asset) Prediction Application",
    version="1.0.0"
)

# Configure CORS
origins = [
    "http://localhost:5173",  # Vite default port
    "http://localhost:5174",  # Vite fallback port
    "http://localhost:3000",  # React default port
    "http://localhost:8080",  # Other potential ports
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):517[3-9]$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/auth")
app.include_router(predict_router, prefix="/api")

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "NPA Prediction API is running"}

# Root endpoint
@app.get("/")
async def root():
    return {"message": "NPA Prediction API - Welcome to the full-stack NPA Prediction Application"}

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info("NPA Prediction API starting up")
    logger.info(f"Database URL: {os.getenv('DATABASE_URL', 'sqlite:///./npa_prediction.db')}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
