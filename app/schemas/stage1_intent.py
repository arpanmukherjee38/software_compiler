"""
Stage 1: Intent Extraction Data Contracts

Converts open-ended natural language product prompts into a strict JSON structure
capturing core parameters, entities, features, and requirements.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class FeatureType(str, Enum):
    """Enumeration of recognized feature types."""
    AUTHENTICATION = "authentication"
    PAYMENT = "payment"
    DASHBOARD = "dashboard"
    REPORTING = "reporting"
    NOTIFICATION = "notification"
    MESSAGING = "messaging"
    FILE_MANAGEMENT = "file_management"
    ANALYTICS = "analytics"
    ROLE_BASED_ACCESS = "role_based_access"
    MULTI_TENANCY = "multi_tenancy"
    API_INTEGRATION = "api_integration"
    REAL_TIME = "real_time"
    SEARCH = "search"
    CACHING = "caching"
    OTHER = "other"


class Entity(BaseModel):
    """
    Represents a core entity/model in the application.
    E.g., User, Product, Order, Contact, etc.
    """
    name: str = Field(..., description="Entity name (e.g., 'User', 'Contact', 'Order')")
    description: Optional[str] = Field(None, description="Short description of the entity's purpose")
    properties: List[str] = Field(default_factory=list, description="Identified properties/attributes")
    relationships: Dict[str, str] = Field(default_factory=dict, description="Relationships to other entities (entity_name -> relationship_type)")


class Feature(BaseModel):
    """
    Represents a recognized feature or capability in the application.
    """
    name: str = Field(..., description="Feature name")
    type: FeatureType = Field(..., description="Categorized feature type")
    description: str = Field(..., description="Detailed description of the feature")
    priority: int = Field(default=5, ge=1, le=10, description="Priority level (1-10, 10 being highest)")
    dependencies: List[str] = Field(default_factory=list, description="Feature dependencies (other feature names)")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")


class Requirement(BaseModel):
    """
    Represents a structured requirement extracted from the prompt.
    """
    id: str = Field(..., description="Unique requirement ID")
    text: str = Field(..., description="Original requirement text")
    type: str = Field(..., description="Type (e.g., 'functional', 'non-functional', 'security')")
    resolved: bool = Field(default=False, description="Whether requirement is fully resolved")
    clarification_needed: bool = Field(default=False, description="Whether clarification is needed")


class Ambiguity(BaseModel):
    """
    Represents an identified ambiguity or unclear requirement.
    """
    description: str = Field(..., description="Description of the ambiguity")
    affected_components: List[str] = Field(default_factory=list, description="Components affected by this ambiguity")
    suggested_assumption: str = Field(..., description="System's suggested assumption to resolve")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence in the assumption (0-1)")


class IntentExtraction(BaseModel):
    """
    Stage 1 Output: Complete intent extraction contract.
    
    This is the foundational model that captures all extracted intent from the raw user prompt
    before proceeding to system design.
    """
    prompt_hash: str = Field(..., description="Hash of the original prompt for tracking")
    application_name: str = Field(..., description="Identified application name or type")
    application_description: str = Field(..., description="Comprehensive description of the application")
    
    # Core extracted components
    core_entities: List[Entity] = Field(default_factory=list, description="Identified core entities/models")
    features: List[Feature] = Field(default_factory=list, description="Identified features and capabilities")
    requirements: List[Requirement] = Field(default_factory=list, description="Structured requirements")
    
    # Identified integrations
    external_integrations: List[str] = Field(default_factory=list, description="Third-party integrations (e.g., 'Stripe', 'Auth0')")
    
    # Role/permission related
    identified_roles: List[str] = Field(default_factory=list, description="Identified user roles (e.g., 'Admin', 'Customer', 'Premium User')")
    
    # Architecture hints
    estimated_complexity: str = Field(default="medium", description="Estimated complexity (low, medium, high)")
    estimated_entity_count: int = Field(default=5, ge=1, description="Estimated number of core entities")
    
    # Ambiguities and assumptions
    ambiguities: List[Ambiguity] = Field(default_factory=list, description="Identified ambiguities and unclear requirements")
    assumptions_logged: List[str] = Field(default_factory=list, description="Explicit assumptions made by the system")
    
    # Metadata
    extraction_confidence: float = Field(default=0.8, ge=0.0, le=1.0, description="Confidence in the extraction (0-1)")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    
    # Validation tracking
    is_complete: bool = Field(default=True, description="Whether extraction is deemed complete")
    missing_information: List[str] = Field(default_factory=list, description="Information that was expected but missing")
    
    class Config:
        use_enum_values = True
