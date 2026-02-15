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
        from src.services.integration import extraction_to_itinerary
        from src.core.validation import run_all_checks
        
        llm_service = get_llm_service()
        
        # Step 1: Extract
        extraction = await llm_service.extract_itinerary(request.text)
        
        # Step 2: Convert to Itinerary model
        itinerary = extraction_to_itinerary(extraction)
        
        if itinerary is None:
            # Extraction didn't have enough data for validation
            missing = []
            if not extraction.destination or extraction.destination.lower() == "null":
                missing.append("destination")
            if not extraction.departure_date or extraction.departure_date.lower() == "null":
                missing.append("departure date")
                
            error_msg = f"Insufficient data for validation. Missing: {', '.join(missing)}." if missing else "Insufficient data for validation."
            
            return ExtractionResponse(
                extraction=extraction,
                validation={"note": error_msg, "valid": False},
                success=True
            )
        
        # Step 3: Run existing validation logic
        check_results = run_all_checks(itinerary)
        
        # Convert to validation response format
        validation_result = {
            "destination": itinerary.trip_details.destination,
            "total_checks": len(check_results),
            "passed_checks": sum(1 for r in check_results if r.passed),
            "failed_checks": sum(1 for r in check_results if not r.passed),
            "checks": [
                {
                    "check_name": r.check_name,
                    "passed": r.passed,
                    "message": r.message
                }
                for r in check_results
            ]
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
