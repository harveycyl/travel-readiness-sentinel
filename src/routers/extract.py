"""Extract and validate router - combines LLM extraction with validation logic."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import logging

from src.models.extraction import ExtractionRequest, ExtractionResponse, ItineraryExtraction
from src.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Extraction"])


@router.post("/extract", response_model=ExtractionResponse)
async def extract_itinerary(request: ExtractionRequest) -> ExtractionResponse:
    """
    Extract structured travel itinerary from unstructured text using local LLM.
    
    This endpoint demonstrates the "Local AI Bridge" pattern:
    - Accepts messy user input (emails, messages, etc.)
    - Uses local LLM (Ollama) to extract structured data
    - Returns standardized format compatible with existing validation logic
    
    Example:
        Input: "Flying from SFO to Tokyo next month, staying 10 days"
        Output: Structured JSON with origin, destination, dates, etc.
    """
    try:
        llm_service = get_llm_service()
        
        # Extract using LLM
        extraction = await llm_service.extract_itinerary(request.text)
        
        return ExtractionResponse(
            extraction=extraction,
            success=True
        )
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return ExtractionResponse(
            extraction=ItineraryExtraction(confidence=0.0),
            success=False,
            error=str(e)
        )


@router.post("/extract-and-validate")
async def extract_and_validate(request: ExtractionRequest):
    """
    Extract itinerary and validate travel requirements.
    
    Two-step process:
    1. Extract structured data from text (using LLM)
    2. Validate against travel requirements (using existing logic)
    
    This combines the new AI capabilities with existing deterministic validation.
    """
    try:
        llm_service = get_llm_service()
        
        # Step 1: Extract
        extraction = await llm_service.extract_itinerary(request.text)
        
        # Step 2: Validate (TODO: integrate with existing validation logic)
        # For now, return extraction only
        validation_result = {
            "note": "Validation integration coming in next phase",
            "extracted_data": extraction.model_dump()
        }
        
        return ExtractionResponse(
            extraction=extraction,
            validation=validation_result,
            success=True
        )
        
    except Exception as e:
        logger.error(f"Extract-and-validate failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def llm_health():
    """Check if LLM service is available."""
    try:
        llm_service = get_llm_service()
        health = llm_service.health_check()
        
        if health["status"] == "healthy":
            return JSONResponse(content=health, status_code=200)
        else:
            return JSONResponse(content=health, status_code=503)
            
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "error": str(e)},
            status_code=503
        )
