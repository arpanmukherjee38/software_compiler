"""
Stage 1: Intent Extraction

Converts open-ended natural language product prompts into a strict JSON structure
capturing core parameters, entities, features, and requirements.

Uses Claude 3.5 Sonnet for reasoning over the raw prompt.
"""

import json
import logging
from typing import Optional
import hashlib

from app.core import get_llm_client, get_settings
from app.schemas.stage1_intent import (
    IntentExtraction,
    Entity,
    Feature,
    Requirement,
    Ambiguity,
    FeatureType,
)

logger = logging.getLogger(__name__)


class IntentExtractor:
    """
    Stage 1 of the compilation pipeline.
    
    Extracts structured intent from raw product prompts.
    """
    
    def __init__(self):
        self.llm_client = get_llm_client()
        self.settings = get_settings()
    
    def _hash_prompt(self, prompt: str) -> str:
        """Generate hash of the prompt for tracking."""
        return hashlib.sha256(prompt.encode()).hexdigest()[:16]
    
    def extract_intent(self, raw_prompt: str) -> IntentExtraction:
        """
        Extract structured intent from a raw product prompt.
        
        Args:
            raw_prompt: Open-ended user input describing the application
            
        Returns:
            IntentExtraction object with all extracted information
        """
        logger.info("Starting Stage 1: Intent Extraction")
        
        prompt_hash = self._hash_prompt(raw_prompt)
        
        # First pass: Reasoning to understand the core intent
        intent_reasoning = self._reason_about_intent(raw_prompt)
        
        # Second pass: Structured extraction using Haiku
        extracted_data = self._extract_structured_intent(raw_prompt, intent_reasoning)
        
        # Validate and build the IntentExtraction object
        intent = self._build_intent_object(
            prompt_hash,
            raw_prompt,
            extracted_data,
            intent_reasoning
        )
        
        logger.info(f"Stage 1 completed: Extracted {len(intent.core_entities)} entities, "
                   f"{len(intent.features)} features")
        
        return intent
    
    def _reason_about_intent(self, prompt: str) -> str:
        """
        Use Sonnet to reason about the core intent of the prompt.
        """
        system_prompt = """You are an expert software architect analyzing product requirements.
        
Your task is to deeply analyze the user's product prompt and provide insightful reasoning about:
1. What type of application is being requested
2. Core entities and relationships
3. Key features and their priorities
4. Likely user roles and permissions
5. Any ambiguities or missing information
6. Technology requirements and complexity

Provide thoughtful analysis that will guide schema generation."""
        
        reasoning = self.llm_client.call_sonnet_reasoning(
            system_prompt=system_prompt,
            user_message=f"Analyze this product requirement:\n\n{prompt}",
            max_tokens=self.settings.MAX_TOKENS_STAGE1,
        )
        
        return reasoning
    
    def _extract_structured_intent(self, prompt: str, reasoning: str) -> dict:
        """
        Extract structured intent using Haiku with JSON schema.
        """
        system_prompt = """You are a structured data extraction expert. Extract the following from the product prompt:

1. application_name: Concise name for the application
2. application_description: Detailed description
3. core_entities: List of main entities/models (name, description, properties)
4. features: List of features (name, type, description, priority 1-10, dependencies)
5. requirements: List of requirements (id, text, type, resolved status)
6. external_integrations: Third-party services mentioned (Stripe, Auth0, etc.)
7. identified_roles: User roles mentioned (Admin, Customer, etc.)
8. estimated_complexity: low/medium/high
9. ambiguities: List of unclear points with suggested assumptions
10. assumptions_logged: Explicit assumptions the system is making

Return ONLY a valid JSON object. No markdown, no code blocks."""
        
        extraction_message = f"""Extract structured intent from this product requirement:

REQUIREMENT:
{prompt}

ANALYSIS CONTEXT:
{reasoning}

Return a complete JSON object with all requested fields."""
        
        response = self.llm_client.call_haiku_structured(
            system_prompt=system_prompt,
            user_message=extraction_message,
            max_tokens=self.settings.MAX_TOKENS_STAGE1,
        )
        
        # Parse the JSON response
        try:
            # Clean up response in case it contains markdown
            cleaned = response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("```")[1]
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:]
            
            extracted = json.loads(cleaned)
            return extracted
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse extraction JSON: {str(e)}")
            logger.error(f"Response was: {response}")
            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")
    
    def _build_intent_object(
        self,
        prompt_hash: str,
        original_prompt: str,
        extracted_data: dict,
        reasoning: str
    ) -> IntentExtraction:
        """
        Build and validate the IntentExtraction object from extracted data.
        """
        
        # Extract entities
        entities = []
        for entity_data in extracted_data.get("core_entities", []):
            entity = Entity(
                name=entity_data.get("name", "Unknown"),
                description=entity_data.get("description"),
                properties=entity_data.get("properties", []),
                relationships=entity_data.get("relationships", {})
            )
            entities.append(entity)
        
        # Extract features
        features = []
        for feature_data in extracted_data.get("features", []):
            # Map feature type, defaulting to OTHER if unknown
            feature_type = feature_data.get("type", "other").lower()
            try:
                feature_type_enum = FeatureType(feature_type)
            except ValueError:
                feature_type_enum = FeatureType.OTHER
            
            feature = Feature(
                name=feature_data.get("name", "Unknown"),
                type=feature_type_enum,
                description=feature_data.get("description", ""),
                priority=feature_data.get("priority", 5),
                dependencies=feature_data.get("dependencies", []),
                tags=feature_data.get("tags", [])
            )
            features.append(feature)
        
        # Extract requirements
        requirements = []
        for i, req_data in enumerate(extracted_data.get("requirements", [])):
            requirement = Requirement(
                id=req_data.get("id", f"req_{i}"),
                text=req_data.get("text", ""),
                type=req_data.get("type", "functional"),
                resolved=req_data.get("resolved", False),
                clarification_needed=req_data.get("clarification_needed", False)
            )
            requirements.append(requirement)
        
        # Extract ambiguities
        ambiguities = []
        for amb_data in extracted_data.get("ambiguities", []):
            ambiguity = Ambiguity(
                description=amb_data.get("description", ""),
                affected_components=amb_data.get("affected_components", []),
                suggested_assumption=amb_data.get("suggested_assumption", ""),
                confidence=amb_data.get("confidence", 0.5)
            )
            ambiguities.append(ambiguity)
        
        # Build the IntentExtraction object
        intent = IntentExtraction(
            prompt_hash=prompt_hash,
            application_name=extracted_data.get("application_name", "Unknown App"),
            application_description=extracted_data.get("application_description", ""),
            core_entities=entities,
            features=features,
            requirements=requirements,
            external_integrations=extracted_data.get("external_integrations", []),
            identified_roles=extracted_data.get("identified_roles", []),
            estimated_complexity=extracted_data.get("estimated_complexity", "medium"),
            estimated_entity_count=len(entities),
            ambiguities=ambiguities,
            assumptions_logged=extracted_data.get("assumptions_logged", []),
            extraction_confidence=extracted_data.get("extraction_confidence", 0.8),
            tags=extracted_data.get("tags", []),
            is_complete=len(ambiguities) == 0 or all(not a.confidence < 0.6 for a in ambiguities),
            missing_information=extracted_data.get("missing_information", []),
        )
        
        return intent


def create_intent_extractor() -> IntentExtractor:
    """Factory function to create an IntentExtractor instance."""
    return IntentExtractor()
