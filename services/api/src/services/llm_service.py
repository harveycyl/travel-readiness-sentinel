"""
LLM Service for itinerary extraction using local Ollama models.

This service provides a swappable AI backend - works with both:
- Local Ollama (http://ollama:11434) for development
- Azure OpenAI (https://<resource>.openai.azure.com) for production

Simply change the LLM_BASE_URL environment variable to switch providers.
"""

import os
import logging
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential

import instructor
from openai import OpenAI
from pydantic import ValidationError

from src.models.extraction import ItineraryExtraction

logger = logging.getLogger(__name__)


class LLMService:
    """
    Service for extracting structured itinerary data from unstructured text.
    
    Uses instructor library to patch OpenAI client for structured output.
    Compatible with both Ollama (local) and Azure OpenAI (production).
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize LLM service with swappable backend configuration.
        
        Args:
            base_url: LLM API endpoint (default: http://ollama:11434/v1)
            model_name: Model to use (default: llama3.1:8b)
            api_key: API key for authenticated services (default: "ollama" for local)
        """
        self.base_url = base_url or os.getenv("LLM_BASE_URL", "http://ollama:11434/v1")
        self.model_name = model_name or os.getenv("LLM_MODEL_NAME", "llama3.1:8b")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "ollama")
        
        # Create OpenAI client
        self.raw_client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key
        )
        
        # Patch with instructor for structured output
        self.client = instructor.from_openai(
            self.raw_client,
            mode=instructor.Mode.JSON  # Use JSON mode for better Ollama compatibility
        )
        
        logger.info(
            f"Initialized LLM service - Model: {self.model_name}, "
            f"Endpoint: {self.base_url}"
        )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def extract_itinerary(self, text: str) -> ItineraryExtraction:
        """
        Extract structured itinerary from unstructured text.
        
        Uses direct LLM call with JSON parsing (bypasses instructor for simplicity).
        
        Args:
            text: Unstructured travel information (email, message, etc.)
            
        Returns:
            ItineraryExtraction model with structured data
            
        Raises:
            ValidationError: If LLM output doesn't match schema after retries
            Exception: If LLM service is unavailable
        """
        import json
        import re
        
        llm_output = ""  # Declare here so it's accessible in except blocks
        
        try:
            logger.info(f"Extracting itinerary from text (length: {len(text)})")
            
            # Create focused prompt for validation-only extraction
            system_prompt = """You are a travel date extraction assistant.
Extract ONLY the dates needed for travel validation. Return ONLY a valid JSON object.
Be conservative with confidence - only use high values if dates are explicitly stated."""

            user_prompt = f"""Extract travel dates from this text:

{text}

Return JSON with ONLY these fields (use null for missing):
{{
  "destination": "city/country name or null",
  "departure_date": "YYYY-MM-DD or null (flight departure)",
  "return_date": "YYYY-MM-DD or null (flight return)",
  "hotel_check_in": "YYYY-MM-DD or null (hotel check-in)",
  "hotel_check_out": "YYYY-MM-DD or null (hotel check-out)",
  "confidence": 0.0 to 1.0
}}

CRITICAL:
- If hotel dates aren't explicitly mentioned, use null (don't guess from flight dates)
- Return ONLY the JSON, no markdown, no explanation"""
            
            # Call LLM directly (no instructor)
            response = self.raw_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            llm_output = response.choices[0].message.content
            logger.info(f"LLM raw output: {llm_output[:200]}")
            
            # Extract JSON from potential markdown code blocks
            if "```json" in llm_output:
                json_str = llm_output.split("```json")[1].split("```")[0].strip()
            elif "```" in llm_output:
                json_str = llm_output.split("```")[1].split("```")[0].strip()
            elif "{" in llm_output and "}" in llm_output:
                start = llm_output.find("{")
                end = llm_output.rfind("}") + 1
                json_str = llm_output[start:end]
            else:
                json_str = llm_output
            
            # Parse to dict
            data = json.loads(json_str)
            
            # Create ItineraryExtraction from parsed data (matching the actual model fields!)
            extraction = ItineraryExtraction(
                destination=data.get("destination"),
                departure_date=data.get("departure_date"),
                return_date=data.get("return_date"),
                hotel_check_in=data.get("hotel_check_in"),
                hotel_check_out=data.get("hotel_check_out"),
                confidence=data.get("confidence", 0.5),
                raw_text_snippet=text[:500] if len(text) > 500 else text
            )
            
            logger.info(
                f"✓ LLM extraction SUCCESS - "
                f"Destination: {extraction.destination}, "
                f"Flight: {extraction.departure_date} to {extraction.return_date or 'N/A'}, "
                f"Hotel: {extraction.hotel_check_in or 'N/A'} to {extraction.hotel_check_out or 'N/A'}, "
                f"Confidence: {extraction.confidence:.2f} (from LLM)"
            )
            
            # Log what fields are missing (important for debugging)
            missing_fields = []
            if not extraction.destination:
                missing_fields.append("destination")
            if not extraction.return_date:
                missing_fields.append("return_date")
            if not extraction.hotel_check_in:
                missing_fields.append("hotel_check_in")
            if not extraction.hotel_check_out:
                missing_fields.append("hotel_check_out")
            
            if missing_fields:
                logger.warning(f"Missing fields: {', '.join(missing_fields)}")
            
            return extraction
            
        except json.JSONDecodeError as e:
            # ERROR CASE: LLM returned invalid JSON
            logger.error(f"❌ Failed to parse JSON from LLM output: {e}")
            logger.error(f"LLM output was: {llm_output[:500]}")
            return ItineraryExtraction(
                confidence=0.0,  # No confidence score - extraction failed!
                raw_text_snippet=text[:500]
            )
        except ValidationError as e:
            # ERROR CASE: JSON was valid but didn't match our model
            logger.error(f"❌ LLM output validation failed: {e}")
            return ItineraryExtraction(
                confidence=0.0,  # No confidence score - extraction failed!
                raw_text_snippet=text[:500]
            )
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            logger.error(f"LLM output was: {llm_output[:500] if llm_output else 'N/A'}")
            return ItineraryExtraction(
                confidence=0.0,
                raw_text_snippet=text[:500]
            )
    
    def health_check(self) -> dict:
        """
        Check if LLM service is available.
        
        Returns:
            dict with health status
        """
        try:
            # Use raw client for simple health check (no structured output needed)
            response = self.raw_client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return {
                "status": "healthy",
                "model": self.model_name,
                "endpoint": self.base_url
            }
        except Exception as e:
            logger.error(f"LLM health check failed: {e}")
            return {
                "status": "unhealthy",
                "model": self.model_name,
                "endpoint": self.base_url,
                "error": str(e)
            }


# Global singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """
    Get or create the global LLM service instance.
    
    Returns:
        LLMService singleton
    """
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
