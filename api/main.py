"""
FastAPI REST API for Waste Volume Prediction System
Provides endpoints for daily, weekly, and monthly predictions
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Any, Dict, List, Union
from datetime import datetime

# Import predictor
try:
    from predict import WasteVolumePredictor
    predictor = WasteVolumePredictor()
    PREDICTOR_LOADED = True
except FileNotFoundError as e:
    PREDICTOR_LOADED = False
    PREDICTOR_ERROR = str(e)


# Create FastAPI app
app = FastAPI(
    title="Waste Volume Prediction API",
    description="REST API for predicting waste volume using Machine Learning",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response
class PredictionInput(BaseModel):
    """Input schema for prediction"""
    date: str = Field(..., description="Date in YYYY-MM-DD format", example="2025-01-15")
    temperature: float = Field(..., ge=24.0, le=35.0, description="Temperature in Celsius", example=30.5)
    rainfall: float = Field(..., ge=0.0, le=120.0, description="Rainfall in mm", example=5.0)
    humidity: float = Field(..., ge=55.0, le=95.0, description="Humidity percentage", example=75.0)
    holiday: int = Field(..., ge=0, le=1, description="Holiday flag (0=No, 1=Yes)", example=0)
    weekend: int = Field(..., ge=0, le=1, description="Weekend flag (0=No, 1=Yes)", example=0)
    population_density: float = Field(..., ge=3000.0, le=15000.0, description="Population density (people/km²)", example=9500.0)
    event_level: int = Field(..., ge=0, le=5, description="Event level (0-5)", example=1)
    
    @field_validator('date')
    @classmethod
    def validate_date(cls, v):
        """Validate date format"""
        try:
            datetime.strptime(v, "%Y-%m-%d")
            return v
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")


class DailyPredictionResponse(BaseModel):
    """Response schema for daily prediction"""
    prediction_type: str = "daily"
    date: str
    predicted_waste_volume: float
    unit: str = "tons"
    fleet_recommendation: Dict[str, Union[int, float]]


class WeeklyPredictionResponse(BaseModel):
    """Response schema for weekly prediction"""
    prediction_type: str = "weekly"
    start_date: str
    end_date: str
    total_volume: float
    average_daily: float
    unit: str = "tons"
    daily_predictions: List[Dict]


class MonthlyPredictionResponse(BaseModel):
    """Response schema for monthly prediction"""
    prediction_type: str = "monthly"
    start_date: str
    end_date: str
    total_volume: float
    average_daily: float
    unit: str = "tons"
    daily_predictions: List[Dict]


class HealthResponse(BaseModel):
    """Health check response"""
    model_config = ConfigDict(protected_namespaces=())

    status: str
    model_loaded: bool
    message: str


# Endpoints
@app.get("/", response_model=Dict[str, Any])
async def root():
    """Root endpoint with API information"""
    return {
        "api_name": "Waste Volume Prediction API",
        "version": "1.0.0",
        "description": "REST API for predicting waste volume using Machine Learning",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "daily_prediction": "/predict/daily",
            "weekly_prediction": "/predict/weekly",
            "monthly_prediction": "/predict/monthly"
        },
        "status": "operational" if PREDICTOR_LOADED else "model_not_loaded"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    if PREDICTOR_LOADED:
        return {
            "status": "healthy",
            "model_loaded": True,
            "message": "API is running and model is loaded"
        }
    else:
        return {
            "status": "unhealthy",
            "model_loaded": False,
            "message": f"Model not loaded: {PREDICTOR_ERROR}"
        }


@app.post("/predict/daily", response_model=DailyPredictionResponse)
async def predict_daily(input_data: PredictionInput):
    """
    Predict waste volume for a single day
    
    Args:
        input_data: Input parameters for prediction
    
    Returns:
        Daily prediction with fleet recommendation
    
    Raises:
        HTTPException: If model is not loaded or prediction fails
    """
    if not PREDICTOR_LOADED:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first by running: python src/train_model.py"
        )
    
    try:
        # Convert to dictionary
        input_dict = input_data.model_dump()
        
        # Make prediction
        predicted_volume = predictor.predict_daily(input_dict)
        
        # Calculate fleet recommendation
        fleet_recommendation = predictor.calculate_fleet_recommendation(predicted_volume)
        
        return {
            "prediction_type": "daily",
            "date": input_data.date,
            "predicted_waste_volume": round(predicted_volume, 2),
            "unit": "tons",
            "fleet_recommendation": {
                "trucks_needed": fleet_recommendation['trucks_needed'],
                "truck_capacity": fleet_recommendation['truck_capacity'],
                "total_capacity": fleet_recommendation['total_capacity'],
                "utilization_rate": fleet_recommendation['utilization_rate']
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/weekly", response_model=WeeklyPredictionResponse)
async def predict_weekly(input_data: PredictionInput):
    """
    Predict waste volume for 7 consecutive days
    
    Args:
        input_data: Input parameters for prediction (start date)
    
    Returns:
        Weekly prediction with daily breakdown
    
    Raises:
        HTTPException: If model is not loaded or prediction fails
    """
    if not PREDICTOR_LOADED:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first by running: python src/train_model.py"
        )
    
    try:
        # Convert to dictionary
        input_dict = input_data.model_dump()
        
        # Make prediction
        weekly_result = predictor.predict_weekly(input_dict)
        
        # Get end date from last prediction
        end_date = weekly_result['daily_predictions'][-1]['date']
        
        return {
            "prediction_type": "weekly",
            "start_date": input_data.date,
            "end_date": end_date,
            "total_volume": weekly_result['total_volume'],
            "average_daily": weekly_result['average_daily'],
            "unit": "tons",
            "daily_predictions": weekly_result['daily_predictions']
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/monthly", response_model=MonthlyPredictionResponse)
async def predict_monthly(input_data: PredictionInput):
    """
    Predict waste volume for 30 consecutive days
    
    Args:
        input_data: Input parameters for prediction (start date)
    
    Returns:
        Monthly prediction with daily breakdown
    
    Raises:
        HTTPException: If model is not loaded or prediction fails
    """
    if not PREDICTOR_LOADED:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first by running: python src/train_model.py"
        )
    
    try:
        # Convert to dictionary
        input_dict = input_data.model_dump()
        
        # Make prediction
        monthly_result = predictor.predict_monthly(input_dict)
        
        # Get end date from last prediction
        end_date = monthly_result['daily_predictions'][-1]['date']
        
        return {
            "prediction_type": "monthly",
            "start_date": input_data.date,
            "end_date": end_date,
            "total_volume": monthly_result['total_volume'],
            "average_daily": monthly_result['average_daily'],
            "unit": "tons",
            "daily_predictions": monthly_result['daily_predictions']
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


# Run with: uvicorn api.main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
