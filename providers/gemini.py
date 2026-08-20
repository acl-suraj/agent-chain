"""Google Gemini API provider implementation."""

import os
import logging
from typing import Optional, Any
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class GeminiProvider:
    """
    Wrapper for Google Gemini API.
    
    Handles API client initialization, model configuration,
    and structured response parsing.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None
    ):
        """
        Initialize Gemini provider.
        
        Args:
            api_key: Gemini API key. If None, reads from GEMINI_API_KEY env var.
            model_name: Model to use. If None, reads from GEMINI_MODEL env var
                       or defaults to 'gemini-1.5-flash'.
        
        Raises:
            ValueError: If API key is not provided and not in environment.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is required. "
                "Set it in .env file or pass as argument."
            )
        
        self.model_name = (
            model_name or 
            os.getenv("GEMINI_MODEL", "gemini-flash-latest")
        )
        
        # Configure the Gemini API
        genai.configure(api_key=self.api_key)
        
        # Initialize the model
        self.model = genai.GenerativeModel(self.model_name)
        
        logger.info(f"Initialized Gemini provider with model: {self.model_name}")
    
    def generate_text(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None
    ) -> tuple[str, dict]:
        """
        Generate text using Gemini.
        
        Args:
            prompt: Input prompt for generation.
            temperature: Sampling temperature (0.0 to 1.0).
            max_output_tokens: Maximum tokens to generate.
        
        Returns:
            Tuple of (generated_text, usage_metadata_dict)
            
        Raises:
            Exception: If API call fails.
        """
        try:
            generation_config = {
                "temperature": temperature,
            }
            if max_output_tokens:
                generation_config["max_output_tokens"] = max_output_tokens
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            # Extract text
            text = response.text
            
            # Extract usage metadata if available
            usage_metadata = {}
            if hasattr(response, 'usage_metadata'):
                metadata = response.usage_metadata
                usage_metadata = {
                    "prompt_tokens": getattr(metadata, 'prompt_token_count', 0),
                    "completion_tokens": getattr(metadata, 'candidates_token_count', 0),
                    "total_tokens": getattr(metadata, 'total_token_count', 0),
                }
            
            logger.debug(f"Generated {len(text)} chars, tokens: {usage_metadata}")
            
            return text, usage_metadata
            
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise
    
    def generate_json(
        self,
        prompt: str,
        temperature: float = 0.7
    ) -> tuple[str, dict]:
        """
        Generate JSON response using Gemini.
        
        This is a convenience method that adds JSON formatting
        instructions to the prompt.
        
        Args:
            prompt: Input prompt for generation.
            temperature: Sampling temperature.
        
        Returns:
            Tuple of (json_string, usage_metadata_dict)
        """
        json_prompt = f"{prompt}\n\nRespond ONLY with valid JSON. No additional text."
        return self.generate_text(json_prompt, temperature=temperature)
