"""
Stage 3: Schema Generation Data Contracts

Defines the outputs of the 4 parallel schema generation tasks:
3a. UI Schema
3b. API Schema
3c. Database Schema
3d. Auth Rules
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ComponentType(str, Enum):
    """UI component types."""
    BUTTON = "button"
    INPUT = "input"
    SELECT = "select"
    CHECKBOX = "checkbox"
    RADIO = "radio"
    TEXTAREA = "textarea"
    DATE_PICKER = "date_picker"
    TABLE = "table"
    FORM = "form"
    MODAL = "modal"
    SIDEBAR = "sidebar"
    HEADER = "header"
    FOOTER = "footer"
    CARD = "card"
    GRID = "grid"
    OTHER = "other"


class FieldType(str, Enum):
    """Data types for form fields and database columns."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    EMAIL = "email"
    URL = "url"
    PHONE = "phone"
    UUID = "uuid"
    JSON = "json"
    ARRAY = "array"
    ENUM = "enum"
    OBJECT = "object"


class UIComponent(BaseModel):
    """
    Represents a UI component (button, input, table, etc.).
    """
    id: str = Field(..., description="Unique component ID")
    type: ComponentType = Field(..., description="Component type")
    label: Optional[str] = Field(None, description="Display label for the component")
    name: str = Field(..., description="Component name/identifier")
    description: Optional[str] = Field(None, description="Component description")
    required: bool = Field(default=False, description="Whether this component is required")
    placeholder: Optional[str] = Field(None, description="Placeholder text (for inputs)")
    field_type: Optional[FieldType] = Field(None, description="Data type if applicable")
    default_value: Optional[Any] = Field(None, description="Default value")
    validation_rules: List[str] = Field(default_factory=list, description="Validation rules (e.g., 'min_length:5', 'pattern:email')")
    options: List[Dict[str, Any]] = Field(default_factory=list, description="Options for select/radio components")
    error_message: Optional[str] = Field(None, description="Custom error message")


class RouteDefinition(BaseModel):
    """
    Represents a route/URL path in the application.
    """
    path: str = Field(..., description="Route path (e.g., '/dashboard', '/contacts/:id')")
    page_id: str = Field(..., description="Associated page ID")
    page_name: str = Field(..., description="Associated page name")
    required_roles: List[str] = Field(default_factory=list, description="Roles with access")
    description: Optional[str] = Field(None, description="Route description")


class UISchema(BaseModel):
    """
    Stage 3a Output: Complete UI schema with components and routes.
    """
    schema_id: str = Field(..., description="Unique schema ID")
    components: List[UIComponent] = Field(default_factory=list, description="All UI components")
    routes: List[RouteDefinition] = Field(default_factory=list, description="All routes/pages")
    component_hierarchy: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Component containment hierarchy (parent_id -> [child_ids])"
    )
    form_mappings: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Form-to-component mappings (form_id -> [component_ids])"
    )


class RequestPayload(BaseModel):
    """
    Represents the structure of a request payload.
    """
    content_type: str = Field(default="application/json", description="Content type (e.g., 'application/json')")
    required_fields: List[str] = Field(default_factory=list, description="Required fields in request")
    fields: Dict[str, FieldType] = Field(default_factory=dict, description="Field names and their types")
    example: Optional[Dict[str, Any]] = Field(None, description="Example request payload")


class ResponsePayload(BaseModel):
    """
    Represents the structure of a response payload.
    """
    status_code: int = Field(default=200, description="HTTP status code")
    content_type: str = Field(default="application/json", description="Content type")
    fields: Dict[str, FieldType] = Field(default_factory=dict, description="Field names and their types")
    example: Optional[Dict[str, Any]] = Field(None, description="Example response payload")


class APIEndpointSchema(BaseModel):
    """
    Detailed schema of a single API endpoint.
    """
    id: str = Field(..., description="Endpoint ID")
    path: str = Field(..., description="API path")
    method: str = Field(..., description="HTTP method (GET, POST, etc.)")
    description: str = Field(..., description="Endpoint description")
    authentication: Dict[str, Any] = Field(default_factory=dict, description="Authentication requirements")
    request: Optional[RequestPayload] = Field(None, description="Request payload structure")
    response: Optional[ResponsePayload] = Field(None, description="Response payload structure")
    error_responses: List[Dict[str, Any]] = Field(default_factory=list, description="Possible error responses")
    rate_limiting: Optional[Dict[str, Any]] = Field(None, description="Rate limiting rules if applicable")


class APISchema(BaseModel):
    """
    Stage 3b Output: Complete API schema with all endpoints and payloads.
    """
    schema_id: str = Field(..., description="Unique schema ID")
    base_url: str = Field(default="/api", description="Base URL for API")
    version: str = Field(default="1.0", description="API version")
    endpoints: List[APIEndpointSchema] = Field(default_factory=list, description="All API endpoints")
    authentication_schemes: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict,
        description="Authentication schemes (scheme_name -> details)"
    )
    common_headers: Dict[str, str] = Field(default_factory=dict, description="Common request headers")
    error_codes: Dict[int, str] = Field(default_factory=dict, description="API error codes and messages")


class ColumnDefinition(BaseModel):
    """
    Represents a database column.
    """
    name: str = Field(..., description="Column name")
    data_type: str = Field(..., description="SQL data type (VARCHAR, INT, DATETIME, etc.)")
    nullable: bool = Field(default=True, description="Whether column allows NULL")
    default_value: Optional[str] = Field(None, description="Default value")
    primary_key: bool = Field(default=False, description="Whether this is the primary key")
    foreign_key: Optional[str] = Field(None, description="Foreign key reference (table.column)")
    unique: bool = Field(default=False, description="Whether column has unique constraint")
    indexed: bool = Field(default=False, description="Whether column is indexed")
    description: Optional[str] = Field(None, description="Column description")


class TableDefinition(BaseModel):
    """
    Represents a complete database table with DDL details.
    """
    name: str = Field(..., description="Table name")
    description: Optional[str] = Field(None, description="Table description")
    columns: List[ColumnDefinition] = Field(default_factory=list, description="Table columns")
    primary_key: Optional[str] = Field(None, description="Primary key column(s)")
    foreign_keys: Dict[str, str] = Field(default_factory=dict, description="Foreign key constraints (column -> table.column)")
    indexes: List[Dict[str, Any]] = Field(default_factory=list, description="Index definitions")
    constraints: List[str] = Field(default_factory=list, description="Additional constraints")


class DatabaseSchema(BaseModel):
    """
    Stage 3c Output: Complete database schema with DDL statements.
    """
    schema_id: str = Field(..., description="Unique schema ID")
    database_type: str = Field(default="postgresql", description="Database type (postgresql, sqlite, mysql)")
    tables: List[TableDefinition] = Field(default_factory=list, description="All tables")
    views: List[str] = Field(default_factory=list, description="SQL view definitions")
    stored_procedures: List[str] = Field(default_factory=list, description="Stored procedure definitions")
    ddl_statements: List[str] = Field(default_factory=list, description="Raw DDL CREATE TABLE statements")
    seed_data: Dict[str, List[Dict[str, Any]]] = Field(
        default_factory=dict,
        description="Initial seed data (table_name -> list of records)"
    )
    migration_notes: List[str] = Field(default_factory=list, description="Migration or setup notes")


class PermissionDefinition(BaseModel):
    """
    Represents a specific permission.
    """
    resource: str = Field(..., description="Resource identifier (e.g., 'contacts', 'dashboard')")
    action: str = Field(..., description="Action (read, write, delete, execute)")
    description: str = Field(..., description="Description of this permission")
    roles: List[str] = Field(default_factory=list, description="Roles that have this permission")


class TokenDefinition(BaseModel):
    """
    Represents a token type or authentication scheme.
    """
    name: str = Field(..., description="Token/scheme name (e.g., 'JWT', 'API_KEY')")
    description: str = Field(..., description="Description")
    ttl_seconds: Optional[int] = Field(None, description="Token time-to-live in seconds")
    scope: List[str] = Field(default_factory=list, description="Scopes/permissions this token grants")


class AuthRules(BaseModel):
    """
    Stage 3d Output: Complete authentication and authorization rules.
    """
    schema_id: str = Field(..., description="Unique schema ID")
    roles: List[Dict[str, Any]] = Field(default_factory=list, description="Role definitions")
    permissions: List[PermissionDefinition] = Field(default_factory=list, description="Permission definitions")
    tokens: List[TokenDefinition] = Field(default_factory=list, description="Token definitions")
    default_role: str = Field(default="user", description="Default role for new users")
    super_admin_role: str = Field(default="admin", description="Super admin role name")
    auth_flow_description: str = Field(default="", description="Description of the authentication flow")
    session_config: Dict[str, Any] = Field(default_factory=dict, description="Session configuration (timeout, refresh, etc.)")


class SchemaGenerationOutput(BaseModel):
    """
    Composite output of all 4 Stage 3 generation tasks.
    """
    generation_id: str = Field(..., description="Unique generation ID")
    ui_schema: UISchema = Field(..., description="Stage 3a: UI schema")
    api_schema: APISchema = Field(..., description="Stage 3b: API schema")
    database_schema: DatabaseSchema = Field(..., description="Stage 3c: Database schema")
    auth_rules: AuthRules = Field(..., description="Stage 3d: Auth rules")
    generation_timestamp: str = Field(..., description="Timestamp of generation")
    model_used: str = Field(default="claude-3-haiku", description="Model used for generation")
