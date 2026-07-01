from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from datetime import datetime
import os

from .model import predictor
from .database import db

app = FastAPI(title="Fake News Detection API", version="2.0.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictRequest(BaseModel):
    text: str = Field(..., min_length=10, description="The news text to analyze.")

class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    explanation: str
    timestamp: str

@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    if not request.text or len(request.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text must be at least 10 characters long.")
        
    try:
        # Get prediction
        result = predictor.predict(request.text)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        timestamp_now = datetime.utcnow()
            
        # Format standardized response
        response = PredictResponse(
            prediction=result["prediction"],
            confidence=result["confidence"],
            explanation=result.get("explanation", ""),
            timestamp=timestamp_now.isoformat()
        )
        
        # Save to database asynchronously (using fast fire-and-forget for now)
        db.insert_prediction(
            text=request.text[:200] + "..." if len(request.text) > 200 else request.text, 
            prediction=response.prediction, 
            confidence=response.confidence
        )
        
        return response
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal Server Error during prediction.")

@app.get("/history")
async def history(limit: int = 10):
    try:
        return db.get_history(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def stats():
    # Helper endpoint for frontend charts
    try:
        history_data = db.get_history(100) # get up to 100 recent
        total = len(history_data)
        if total == 0:
            return {"fake": 0, "real": 0, "total": 0}
            
        fake_count = sum(1 for item in history_data if item["prediction"] == "Fake News")
        real_count = sum(1 for item in history_data if item["prediction"] == "Real News")
        
        return {
            "fake": fake_count,
            "real": real_count,
            "total": total
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "db_connected": db.client is not None}

# Mount static files for the frontend
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_dir, "index.html"))
