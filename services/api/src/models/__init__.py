"""Models package initialization."""

# Export extraction models for easy import
from .extraction import (
    FlightSegment,
    DocumentRequirement,
    ItineraryExtraction,
    ExtractionRequest,
    ExtractionResponse
)

__all__ = [
    "FlightSegment",
    "DocumentRequirement",
    "ItineraryExtraction",
    "ExtractionRequest",
    "ExtractionResponse"
]
