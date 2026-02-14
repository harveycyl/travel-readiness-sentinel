"""
Pydantic models for LLM-based itinerary extraction.

These models define the structured output schema that the LLM will generate
when extracting travel information from unstructured text.
"""

from datetime import date
from typing import Optional, List
from pydantic import BaseModel, Field


class FlightSegment(BaseModel):
    """Represents a single flight segment in an itinerary."""
    
    origin: str = Field(..., description="3-letter airport code or city name (e.g., 'SFO' or 'San Francisco')")
    destination: str = Field(..., description="3-letter airport code or city name (e.g., 'NRT' or 'Tokyo')")
    departure_date: Optional[str] = Field(None, description="Departure date in YYYY-MM-DD format")
    
    class Config:
        json_schema_extra = {
            "example": {
                "origin": "SFO",
                "destination": "NRT",
                "departure_date": "2026-03-15"
            }
        }


class DocumentRequirement(BaseModel):
    """Represents a travel document requirement extracted from text."""
    
    document_type: str = Field(..., description="Type of document (e.g., 'passport', 'visa', 'vaccination')")
    required: bool = Field(True, description="Whether this document is required")
    notes: Optional[str] = Field(None, description="Additional notes or context")


class ItineraryExtraction(BaseModel):
    """
    Minimal extraction model focused ONLY on validation requirements.
    
    Only extracts fields needed for the 3 validation checks:
    1. Arrival Date Alignment
    2. Full Accommodation Coverage
    3. Exit Strategy Alignment
    """
    
    # Required for validation
    destination: Optional[str] = Field(
        None, 
        description="Destination city or country"
    )
    
    # Flight dates (for validation checks 1 & 3)
    departure_date: Optional[str] = Field(
        None,
        description="Flight departure date in YYYY-MM-DD format"
    )
    return_date: Optional[str] = Field(
        None,
        description="Flight return date in YYYY-MM-DD format"
    )
    
    # Hotel dates (for validation checks 1, 2, & 3)
    hotel_check_in: Optional[str] = Field(
        None,
        description="Hotel check-in date in YYYY-MM-DD format"
    )
    hotel_check_out: Optional[str] = Field(
        None,
        description="Hotel check-out date in YYYY-MM-DD format"
    )
    
    # Metadata
    confidence: Optional[float] = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Extraction confidence score (0-1). None if extraction failed."
    )
    
    raw_text_snippet: Optional[str] = Field(
        None,
        description="Snippet of original text for debugging",
        max_length=500
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "origin": "United States",
                "destination": "Japan",
                "departure_date": "2026-03-15",
                "duration_days": 10,
                "purpose": "tourism",
                "nationality": "US",
                "flights": [
                    {
                        "origin": "SFO",
                        "destination": "NRT",
                        "departure_date": "2026-03-15"
                    }
                ],
                "confidence": 0.9
            }
        }


class ExtractionRequest(BaseModel):
    """Request model for the extraction endpoint."""
    
    text: str = Field(
        ..., 
        description="Unstructured text containing travel information (email, message, etc.)", 
        min_length=10
    )
    
    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "text": "I'm flying from San Francisco to Tokyo on March 15, 2026, and coming back on March 25. I've booked my hotel from March 15 to March 25. US citizen, traveling for tourism."
                },
                {
                    "text": "Flying from NYC to Paris on April 1st, 2026. I'll stay there for 2 weeks (returning April 15th). Hotel reservation is from April 1 through April 15. This is for a business trip. I'm a Canadian citizen."
                },
                {
                    "text": "Hey! Just got my tickets. Departing London for Dubai on May 10, back on May 20. Staying at Burj Al Arab the whole time. It's for a wedding."
                }
            ]
        }


class ExtractionResponse(BaseModel):
    """Response model combining extraction and validation results."""
    
    extraction: ItineraryExtraction
    validation: Optional[dict] = None  # Will be populated with validation results
    success: bool = Field(default=True)
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "extraction": {
                    "origin": "United States",
                    "destination": "Japan",
                    "departure_date": "2026-03-15",
                    "duration_days": 10,
                    "purpose": "tourism",
                    "nationality": "US",
                    "confidence": 0.9
                },
                "validation": {
                    "valid": True,
                    "issues": [],
                    "recommendations": ["Consider purchasing travel insurance"]
                },
                "success": True
            }
        }
