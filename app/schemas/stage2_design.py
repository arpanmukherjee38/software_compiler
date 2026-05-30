"""
Stage 2: System Design Blueprint Data Contracts

Blueprints the logical architecture of the application before code/schema generation.
Maps out pages, API endpoints, database tables, business rules, and permission matrices.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class PageType(str, Enum):
    """Enumeration of page/view types."""
    DASHBOARD = "dashboard"
    LIST = "list"
    DETAIL = "detail"
    FORM = "form"
    MODAL = "modal"
    REPORT = "report"
    SETTINGS = "settings"
    ADMIN_PANEL = "admin_panel"
    LOGIN = "login"
    LANDING = "landing"
    OTHER = "other"


class HTTPMethod(str, Enum):
    """HTTP methods for API endpoints."""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    OPTIONS = "OPTIONS"


class PageDefinition(BaseModel):
    """
    Represents a UI page/view in the application.
    """
    id: str = Field(..., description="Unique page ID (e.g., 'dashboard', 'user-list')")
    name: str = Field(..., description="Display name of the page")
    page_type: PageType = Field(..., description="Type of page")
    description: str = Field(..., description="Description of the page's purpose")
    required_roles: List[str] = Field(default_factory=list, description="Roles with access to this page")
    related_api_endpoints: List[str] = Field(default_factory=list, description="API endpoints this page depends on")
    core_entities: List[str] = Field(default_factory=list, description="Core entities displayed/managed on this page")
    features: List[str] = Field(default_factory=list, description="Features accessible on this page")
    child_pages: List[str] = Field(default_factory=list, description="Child pages or modals")


class APIEndpoint(BaseModel):
    """
    Represents a single API endpoint.
    """
    id: str = Field(..., description="Unique endpoint ID (e.g., 'create-contact')")
    path: str = Field(..., description="API path (e.g., '/api/contacts')")
    method: HTTPMethod = Field(..., description="HTTP method")
    description: str = Field(..., description="Description of endpoint purpose")
    required_roles: List[str] = Field(default_factory=list, description="Roles required to access")
    request_entity: Optional[str] = Field(None, description="Primary entity in request payload")
    response_entity: Optional[str] = Field(None, description="Primary entity in response")
    query_params: List[str] = Field(default_factory=list, description="Supported query parameters")
    authentication_required: bool = Field(default=True, description="Whether endpoint requires authentication")


class APIEndpointGroup(BaseModel):
    """
    Groups related API endpoints by resource/feature.
    """
    id: str = Field(..., description="Unique group ID (e.g., 'contacts-api')")
    name: str = Field(..., description="Group name (e.g., 'Contacts API')")
    description: str = Field(..., description="Description of this API group")
    resource_name: str = Field(..., description="Primary resource name (e.g., 'Contact')")
    endpoints: List[APIEndpoint] = Field(default_factory=list, description="Endpoints in this group")
    base_path: str = Field(default="", description="Base path prefix for all endpoints in group")


class DatabaseTable(BaseModel):
    """
    Represents a database table structure (high-level blueprint).
    """
    name: str = Field(..., description="Table name")
    description: str = Field(..., description="Purpose of the table")
    primary_key: str = Field(default="id", description="Primary key column name")
    columns: List[str] = Field(default_factory=list, description="Core column names")
    foreign_keys: Dict[str, str] = Field(default_factory=dict, description="Foreign key mappings (column -> referenced_table)")
    indexes: List[str] = Field(default_factory=list, description="Indexed columns")
    unique_constraints: List[str] = Field(default_factory=list, description="Columns with unique constraints")


class BusinessRule(BaseModel):
    """
    Represents a business rule or constraint in the system.
    """
    id: str = Field(..., description="Unique rule ID")
    description: str = Field(..., description="Description of the rule")
    affected_entities: List[str] = Field(default_factory=list, description="Entities affected by this rule")
    validation_logic: str = Field(..., description="High-level description of validation logic")
    error_message: Optional[str] = Field(None, description="User-facing error message if rule violated")


class RolePermissionMatrix(BaseModel):
    """
    Defines roles and their permissions across pages and endpoints.
    """
    role_name: str = Field(..., description="Role name (e.g., 'Admin', 'Customer')")
    description: str = Field(..., description="Description of the role")
    permissions: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Permissions mapping: resource_id -> list of actions (read, write, delete, etc.)"
    )
    page_access: List[str] = Field(default_factory=list, description="Pages this role can access")
    api_access: List[str] = Field(default_factory=list, description="API endpoints this role can access")


class SystemDesignBlueprint(BaseModel):
    """
    Stage 2 Output: Complete system design blueprint.
    
    This is the architectural blueprint that guides all subsequent schema generation.
    """
    blueprint_id: str = Field(..., description="Unique blueprint ID")
    application_name: str = Field(..., description="Application name from Stage 1")
    design_version: str = Field(default="1.0", description="Design version")
    
    # UI/Page Architecture
    pages: List[PageDefinition] = Field(default_factory=list, description="All pages/views in the application")
    
    # API Architecture
    api_groups: List[APIEndpointGroup] = Field(default_factory=list, description="Groups of related API endpoints")
    
    # Database Architecture
    core_tables: List[DatabaseTable] = Field(default_factory=list, description="Core database tables")
    
    # Business Logic
    business_rules: List[BusinessRule] = Field(default_factory=list, description="Business rules and constraints")
    
    # Access Control
    roles: List[RolePermissionMatrix] = Field(default_factory=list, description="Role-based access control matrix")
    
    # System Characteristics
    is_multi_tenant: bool = Field(default=False, description="Whether system is multi-tenant")
    is_real_time: bool = Field(default=False, description="Whether system requires real-time features")
    requires_notifications: bool = Field(default=False, description="Whether system requires notifications")
    requires_payments: bool = Field(default=False, description="Whether system requires payment processing")
    external_integrations: List[str] = Field(default_factory=list, description="External service integrations")
    
    # Architecture notes
    architecture_notes: str = Field(default="", description="Free-form architecture notes")
    design_rationale: Dict[str, str] = Field(default_factory=dict, description="Key design decisions and rationale")
    
    # Compliance & Security
    security_considerations: List[str] = Field(default_factory=list, description="Security considerations")
    data_privacy_notes: List[str] = Field(default_factory=list, description="Data privacy and compliance notes")
    
    # Validation
    is_validated: bool = Field(default=False, description="Whether blueprint has been validated")
    validation_errors: List[str] = Field(default_factory=list, description="Any validation errors found")
    
    class Config:
        use_enum_values = True
