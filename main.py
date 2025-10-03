import asyncio
import json
import logging
import random
from contextlib import asynccontextmanager
from typing import Dict, Any
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.responses import JSONResponse


logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

background_task_running = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages lifespan events"""

    logger.info("Starting log generator background task...")  # Startup
    task = asyncio.create_task(log_generator_task())

    yield

    #Shutdown
    global background_task_running
    background_task_running = False
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    logger.info("Stopping log generator background task...")


app = FastAPI(title = "Log Generator", description = "FastAPI app that generates random logs", lifespan=lifespan)

def generate_random_log() -> Dict[str , Any]:
    """Generate a random log entry with timestamp, level, and message"""

    levels = ["INFO", "WARNING", "ERROR"]
    messages = [
        "User authentication successful",
        "Database connection established",
        "Cache miss for key: user_123",
        "API request processed successfully",
        "Memory usage at 75%",
        "Failed to connect to external service",
        "Configuration loaded successfully",
        "Background job completed",
        "Rate limit exceeded for IP: 192.168.1.1",
        "File upload completed",
        "Database query took 2.5 seconds",
        "SSL certificate expires in 30 days",
        "User session expired",
        "Backup process started",
        "Error processing payment: insufficient funds"

    ]
    
    return {
        "timestamp" : datetime.now(timezone.utc).isoformat(),
        "level" : random.choice(levels),
        "message" : random.choice(messages)

    }


async def log_generator_task():
    """Background task that generates logs every 5 seconds."""

    global background_task_running
    background_task_running = True
    
    while background_task_running:
        try:
            log_entry = generate_random_log() #Logs generated entry
            logger.info(f"Generated log: {json.dumps(log_entry)}")
            await asyncio.sleep(5) #5 sec intervals
        except Exception as e:
            logger.error(f"Error in log generator task: {e}")
            await asyncio.sleep(5)


@app.get("/health")
async def health_check():
    """Health check endpoint."""

    return JSONResponse(
        status_code = 200,
        content={
            "status" : "healthy",
            "timestamp" : datetime.now(timezone.utc).isoformat(),
            "service" : "log-generator"
        }
    )

@app.get("/")
async def root():
    """Root endpoint with basic information."""

    return {
        "message" : "Log Generator API",
        "description" : "A FastAPI app that generates random logs every 5 seconds",
        "endpoints" : {
            "health" : "/health",
            "docs" : "/docs",
            "redoc" : "/redoc"

        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0", port=8000)