"""
LLM Client Module

Wraps the Anthropic SDK with helper methods for the 5-stage pipeline.
"""

from anthropic import Anthropic
from typing import Optional, Dict, Any
import json
import logging
from .config import Settings

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Wrapper around Anthropic SDK for the Software Generation Compiler.
    
    Provides convenience methods for:
    - Intent extraction (Stage 1)
    - System design (Stage 2)
    - Schema generation (Stage 3)
    - Cross-layer refinement (Stage 4)
    - Error recovery and repair (Stage 5)
    """
    
    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize the LLM client.
        
        Args:
            settings: Application settings (uses default if None)
        """
        self.settings = settings or Settings()
        # Defer client creation to avoid failing on import if API key is missing
        self._client = None
        self.conversation_history: Dict[str, list] = {}  # For multi-turn conversations
        
    @property
    def client(self):
        """Lazy-load the Anthropic client on first use."""
        if self._client is None:
            if not self.settings.ANTHROPIC_API_KEY:
                raise ValueError(
                    "ANTHROPIC_API_KEY environment variable is not set. "
                    "Please set it before using the LLM client."
                )
            self._client = Anthropic(api_key=self.settings.ANTHROPIC_API_KEY)
        return self._client
        
    def call_sonnet_reasoning(
        self,
        system_prompt: str,
        user_message: str,
        conversation_id: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Call Claude 3.5 Sonnet for reasoning tasks.
        
        Args:
            system_prompt: System-level instructions
            user_message: User query/instruction
            conversation_id: ID for multi-turn conversation tracking
            temperature: Sampling temperature (default: TEMPERATURE_REASONING)
            max_tokens: Maximum tokens in response
            
        Returns:
            Text response from Claude
        """
        if temperature is None:
            temperature = self.settings.TEMPERATURE_REASONING
        if max_tokens is None:
            max_tokens = 2000
            
        try:
            response = self.client.messages.create(
                model=self.settings.MODEL_SONNET,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )
            
            result = response.content[0].text
            
            # Log for cost tracking
            logger.info(
                f"Sonnet call completed: "
                f"input_tokens={response.usage.input_tokens}, "
                f"output_tokens={response.usage.output_tokens}"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error calling Sonnet: {str(e)}")
            raise
    
    def call_haiku_structured(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Call Claude 3.5 Haiku for structured generation tasks.
        
        Args:
            system_prompt: System-level instructions with format requirements
            user_message: User query/instruction
            json_schema: Optional JSON schema to enforce structure
            temperature: Sampling temperature (default: TEMPERATURE_STRUCTURED)
            max_tokens: Maximum tokens in response
            
        Returns:
            Structured text response (typically JSON) from Claude
        """
        if temperature is None:
            temperature = self.settings.TEMPERATURE_STRUCTURED
        if max_tokens is None:
            max_tokens = 2000
            
        try:
            # Append schema hint if provided
            full_system = system_prompt
            if json_schema:
                full_system += f"\n\nExpected JSON schema:\n{json_schema}"
            
            response = self.client.messages.create(
                model=self.settings.MODEL_HAIKU,
                max_tokens=max_tokens,
                temperature=temperature,
                system=full_system,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )
            
            result = response.content[0].text
            
            # Log for cost tracking
            logger.info(
                f"Haiku call completed: "
                f"input_tokens={response.usage.input_tokens}, "
                f"output_tokens={response.usage.output_tokens}"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error calling Haiku: {str(e)}")
            raise
    
    def call_repair_loop(
        self,
        system_prompt: str,
        original_schema: str,
        error_message: str,
        error_context: Optional[Dict[str, Any]] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Call the repair loop to fix broken schemas based on error messages.
        
        This is used in Stage 5 when SQLite execution fails and we need
        to surgically fix the broken schema.
        
        Args:
            system_prompt: System instructions for repair
            original_schema: The schema that failed
            error_message: The error from SQLite
            error_context: Additional context about the failure
            max_tokens: Maximum tokens in response
            
        Returns:
            Repaired schema
        """
        if max_tokens is None:
            max_tokens = 2000
        
        repair_message = f"""
The following schema generated an error when executed:

ORIGINAL SCHEMA:
{original_schema}

ERROR MESSAGE:
{error_message}

{"ADDITIONAL CONTEXT: " + str(error_context) if error_context else ""}

Please fix the schema to resolve this error. Return only the corrected schema.
"""
        
        try:
            response = self.client.messages.create(
                model=self.settings.MODEL_SONNET,
                max_tokens=max_tokens,
                temperature=self.settings.REPAIR_TEMPERATURE,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": repair_message}
                ]
            )
            
            result = response.content[0].text
            logger.info(f"Repair loop completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error in repair loop: {str(e)}")
            raise


def get_llm_client(settings: Optional[Settings] = None) -> LLMClient:
    """
    Get or create the LLM client singleton.
    
    Args:
        settings: Application settings (optional)
        
    Returns:
        LLMClient instance
    """
    if not hasattr(get_llm_client, "_instance"):
        get_llm_client._instance = LLMClient(settings)
    return get_llm_client._instance