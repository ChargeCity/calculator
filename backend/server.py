from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime

# Import our models and services
from models.calculation import (
    EVCalculationInput, EVCalculation, EVCalculationSummary, 
    ExchangeRates, Currency
)
from services.calculation_engine import CalculationEngine
from services.currency_service import currency_service

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize services
calc_engine = CalculationEngine()

# Create the main app without a prefix
app = FastAPI(
    title="EV Charging Station ROI Calculator API",
    description="API for calculating ROI and managing EV charging station investments",
    version="1.0.0"
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

# Health check routes
@api_router.get("/")
async def root():
    return {"message": "EV Charging Station ROI Calculator API", "version": "1.0.0"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# EV Calculation endpoints
@api_router.post("/calculations", response_model=EVCalculation)
async def create_calculation(calculation_input: EVCalculationInput):
    """Create a new EV charging station calculation"""
    try:
        # Validate business rules
        validation_errors = calc_engine.validate_inputs(calculation_input)
        if validation_errors:
            raise HTTPException(
                status_code=400,
                detail={"errors": validation_errors}
            )
        
        # Calculate results
        results = calc_engine.calculate_roi(calculation_input)
        
        # Create calculation object
        calculation = EVCalculation(
            name=calculation_input.name,
            equipment_costs=calculation_input.equipment_costs,
            installation_costs=calculation_input.installation_costs,
            operating_costs=calculation_input.operating_costs,
            pricing_strategy=calculation_input.pricing_strategy,
            usage_projections=calculation_input.usage_projections,
            timeline=calculation_input.timeline,
            base_currency=calculation_input.base_currency,
            location=calculation_input.location,
            results=results
        )
        
        # Save to database
        await db.calculations.insert_one(calculation.dict())
        
        return calculation
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error creating calculation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@api_router.get("/calculations/{calculation_id}", response_model=EVCalculation)
async def get_calculation(calculation_id: str):
    """Get a specific calculation by ID"""
    try:
        calculation = await db.calculations.find_one({"id": calculation_id})
        if not calculation:
            raise HTTPException(status_code=404, detail="Calculation not found")
        
        return EVCalculation(**calculation)
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error retrieving calculation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@api_router.put("/calculations/{calculation_id}", response_model=EVCalculation)
async def update_calculation(calculation_id: str, calculation_input: EVCalculationInput):
    """Update an existing calculation"""
    try:
        # Check if calculation exists
        existing = await db.calculations.find_one({"id": calculation_id})
        if not existing:
            raise HTTPException(status_code=404, detail="Calculation not found")
        
        # Validate business rules
        validation_errors = calc_engine.validate_inputs(calculation_input)
        if validation_errors:
            raise HTTPException(
                status_code=400,
                detail={"errors": validation_errors}
            )
        
        # Calculate new results
        results = calc_engine.calculate_roi(calculation_input)
        
        # Update calculation
        updated_calculation = EVCalculation(
            id=calculation_id,
            name=calculation_input.name,
            created_at=existing["created_at"],
            updated_at=datetime.utcnow(),
            equipment_costs=calculation_input.equipment_costs,
            installation_costs=calculation_input.installation_costs,
            operating_costs=calculation_input.operating_costs,
            pricing_strategy=calculation_input.pricing_strategy,
            usage_projections=calculation_input.usage_projections,
            timeline=calculation_input.timeline,
            base_currency=calculation_input.base_currency,
            location=calculation_input.location,
            results=results
        )
        
        # Save to database
        await db.calculations.replace_one(
            {"id": calculation_id}, 
            updated_calculation.dict()
        )
        
        return updated_calculation
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating calculation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@api_router.delete("/calculations/{calculation_id}")
async def delete_calculation(calculation_id: str):
    """Delete a calculation"""
    try:
        result = await db.calculations.delete_one({"id": calculation_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Calculation not found")
        
        return {"message": "Calculation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting calculation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@api_router.get("/calculations", response_model=List[EVCalculationSummary])
async def list_calculations(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    """List calculations with pagination"""
    try:
        # Get calculations with pagination
        calculations = await db.calculations.find().skip(offset).limit(limit).to_list(limit)
        
        # Convert to summary format
        summaries = []
        for calc in calculations:
            summary = EVCalculationSummary(
                id=calc["id"],
                name=calc["name"],
                created_at=calc["created_at"],
                updated_at=calc["updated_at"],
                roi=calc["results"]["roi"],
                total_investment=calc["results"]["total_investment"],
                payback_period=calc["results"]["payback_period"],
                base_currency=calc["base_currency"]
            )
            summaries.append(summary)
        
        return summaries
        
    except Exception as e:
        logging.error(f"Error listing calculations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Currency endpoints
@api_router.get("/exchange-rates", response_model=ExchangeRates)
async def get_exchange_rates():
    """Get current exchange rates"""
    try:
        rates = await currency_service.get_exchange_rates()
        return rates
    except Exception as e:
        logging.error(f"Error getting exchange rates: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@api_router.get("/currencies", response_model=List[Currency])
async def get_supported_currencies():
    """Get list of supported currencies"""
    try:
        return currency_service.get_supported_currencies()
    except Exception as e:
        logging.error(f"Error getting currencies: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
