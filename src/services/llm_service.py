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
        
        Uses retry mechanism (3 attempts) to handle occasional JSON
        generation failures from smaller local models.
        
        Args:
            text: Unstructured travel information (email, message, etc.)
            
        Returns:
            ItineraryExtraction model with structured data
            
        Raises:
            ValidationError: If LLM output doesn't match schema after retries
            Exception: If LLM service is unavailable
        """
        try:
            logger.info(f"Extracting itinerary from text (length: {len(text)})")
            
            # Create the prompt
            system_prompt = """You are a travel itinerary extraction assistant.
Extract structured travel information from the provided text.
Be conservative with confidence scores - only use high confidence if information is explicit.
If information is not mentioned, use null/none rather than guessing."""

            user_prompt = f"""Extract travel information from this text:

{text}

Return a structured JSON object with:
- origin and destination (countries or cities)
- dates (in YYYY-MM-DD format)
- trip duration if mentioned
- purpose of travel
- traveler's nationality if mentioned
- flight segments if mentioned
- any documents mentioned
- confidence score (0.0 to 1.0)"""
            
            # Call LLM with structured output
            extraction = self.client.chat.completions.create(
                model=self.model_name,
                response_model=ItineraryExtraction,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,  # Low temperature for consistent extraction
                max_tokens=1000
            )
            
            # Add raw text snippet for debugging
            extraction.raw_text_snippet = text[:500] if len(text) > 500 else text
            
            logger.info(
                f"Successfully extracted itinerary - "
                f"Confidence: {extraction.confidence:.2f}, "
                f"Origin: {extraction.origin}, "
                f"Destination: {extraction.destination}"
            )
            
            return extraction
            
        except ValidationError as e:
            logger.error(f"LLM output validation failed: {e}")
            # Return low-confidence extraction on validation failure
            return ItineraryExtraction(
                confidence=0.1,
                raw_text_snippet=text[:500]
            )
            
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            raise
    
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
