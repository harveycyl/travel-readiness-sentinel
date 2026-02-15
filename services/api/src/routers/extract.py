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
    
    Uses a confidence-based processing matrix:
    - ✅ High confidence (≥0.7) + valid schema → Process
    - ⚠️  High confidence + missing fields → Reject with helpful message
    - 🛑 Low confidence (<0.7) → Block immediately (prevent hallucinations)
    
    This ensures AI output is both structurally valid AND reliable.
    """
    try:
        from src.services.integration import extraction_to_itinerary
        from src.core.validation import run_all_checks
        
        llm_service = get_llm_service()
        
        # Step 1: Extract with LLM
        extraction = await llm_service.extract_itinerary(request.text)
        
        # Step 2: Confidence Check - Block low confidence immediately
        CONFIDENCE_THRESHOLD = 0.7
        if extraction.confidence < CONFIDENCE_THRESHOLD:
            logger.warning(f"Low confidence extraction blocked: {extraction.confidence:.2f}")
            return ExtractionResponse(
                extraction=extraction,
                validation={
                    "note": f"Low confidence ({extraction.confidence:.2f}). Cannot reliably extract travel information. Please provide clearer details.",
                    "valid": False,
                    "blocked": True,
                    "reason": "confidence_too_low"
                },
                success=True
            )
        
        # Step 3: Convert to Itinerary model (checks for required fields)
        itinerary = extraction_to_itinerary(extraction)
        
        # Step 4: High Confidence + Missing Fields → Helpful rejection
        if itinerary is None:
            # LLM was confident but missing critical fields
            missing = []
            if not extraction.destination or extraction.destination.lower() == "null":
                missing.append("destination")
            if not extraction.departure_date or extraction.departure_date.lower() == "null":
                missing.append("departure date")
            if not extraction.return_date or extraction.return_date.lower() == "null":
                missing.append("return date")
                
            error_msg = f"Missing required information: {', '.join(missing)}. Please provide these details." if missing else "Insufficient data for validation."
            
            logger.info(f"High confidence ({extraction.confidence:.2f}) but missing fields: {missing}")
            return ExtractionResponse(
                extraction=extraction,
                validation={
                    "note": error_msg,
                    "valid": False,
                    "missing_fields": missing,
                    "confidence": extraction.confidence
                },
                success=True
            )
        
        # Step 5: ✅ High Confidence + Valid Schema → Process!
        logger.info(f"Processing extraction with confidence {extraction.confidence:.2f}")
        check_results = run_all_checks(itinerary)
        
        # Convert to validation response format
        validation_result = {
            "destination": itinerary.trip_details.destination,
            "total_checks": len(check_results),
            "passed_checks": sum(1 for r in check_results if r.passed),
            "failed_checks": sum(1 for r in check_results if not r.passed),
            "confidence": extraction.confidence,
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
