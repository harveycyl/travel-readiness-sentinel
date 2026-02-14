"""Integration layer to convert LLM extraction to validation models."""

from datetime import datetime
from typing import Optional

from src.models.extraction import ItineraryExtraction
from src.core.model import Itinerary, TripContext, Flight, Hotel


def extraction_to_itinerary(extraction: ItineraryExtraction) -> Optional[Itinerary]:
    """
    Convert LLM extraction result to Itinerary model for validation.
    
    This bridges the gap between unstructured text extraction (LLM output)
    and deterministic validation (existing validation logic).
    
    Args:
        extraction: LLM extraction result
        
    Returns:
        Itinerary model ready for validation, or None if insufficient data
    """
    
    # Need at least destination and date to create an itinerary
    if not extraction.destination or not extraction.departure_date:
        return None
    
    try:
        # Parse dates - use return_date if available, otherwise use departure_date
        start_date = extraction.departure_date
        end_date = extraction.return_date if extraction.return_date else extraction.departure_date
        
        # Calculate duration from dates
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            duration = (end - start).days
            if duration == 0:
                duration = 1  # Minimum 1 day trip
        except:
            duration = 1  # Default to 1 day if date parsing fails
        
        # Create TripContext
        trip_details = TripContext(
            destination=extraction.destination,
            start_date=start_date,
            end_date=end_date,
            total_duration_days=duration
        )
        
        # Create flights if available
        flights = []
        if extraction.flights:
            for idx, flight_segment in enumerate(extraction.flights):
                if flight_segment.departure_date and flight_segment.origin and flight_segment.destination:
                    # Arrival flight
                    if idx == 0:
                        flights.append(Flight(
                            type="arrival",
                            flight_number=f"EXTRACTED-{idx+1}",
                            arrival_date=flight_segment.departure_date
                        ))
                    # Departure flight
                    else:
                        flights.append(Flight(
                            type="departure",
                            flight_number=f"EXTRACTED-{idx+1}",
                            departure_date=flight_segment.departure_date
                        ))
        
        # If no flights extracted, create default arrival/departure
        if not flights:
            flights = [
                Flight(
                    type="arrival",
                    flight_number="EXTRACTED-ARRIVAL",
                    arrival_date=start_date
                ),
                Flight(
                    type="departure",
                    flight_number="EXTRACTED-DEPARTURE",
                    departure_date=end_date
                )
            ]
        
        # Create accommodation
        # Use hotel-specific dates if LLM extracted them, otherwise use trip dates
        hotel_check_in = extraction.hotel_check_in if extraction.hotel_check_in else start_date
        hotel_check_out = extraction.hotel_check_out if extraction.hotel_check_out else end_date
        
        accommodation = Hotel(
            hotel_name="Not specified - Extracted from text",
            check_in=hotel_check_in,
            check_out=hotel_check_out
        )
        
        # Build itinerary
        itinerary = Itinerary(
            trip_details=trip_details,
            flights=flights,
            accommodation=accommodation
        )
        
        return itinerary
        
    except Exception as e:
        # If conversion fails, return None
        return None

