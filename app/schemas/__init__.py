# app/schemas/__init__.py

# Stage 1: Intent Extraction Data Contracts
from .stage1_intent import (
    IntentExtraction,
    Feature,
    Entity,
    Requirement,
)

# Stage 2: System Design Blueprint Data Contracts
from .stage2_design import (
    SystemDesignBlueprint,
    PageDefinition,
    APIEndpoint,         # <-- APIEndpoint correctly belongs here!
    APIEndpointGroup,
    DatabaseTable,
    BusinessRule,
    RolePermissionMatrix,
)

# Stage 3: Schema Generation Data Contracts
from .stage3_generation import (
    SchemaGenerationOutput,
    UISchema,
    UIComponent,
    APISchema,
    APIEndpointSchema,   # <-- Stage 3 uses APIEndpointSchema, not APIEndpoint!
    DatabaseSchema,
    AuthRules,
)

# Stage 4: Refinement Data Contracts
from .stage4_refinement import (
    RefinementOutput,
    CrossLayerConflict,
    ConsistencyCheck,
)

# Pipeline State Management Contracts
from .pipeline_state import (
    PipelineState,
    StageExecutionLog,
)

__all__ = [
    # Stage 1
    "IntentExtraction",
    "Feature",
    "Entity",
    "Requirement",
    # Stage 2
    "SystemDesignBlueprint",
    "PageDefinition",
    "APIEndpoint",
    "APIEndpointGroup",
    "DatabaseTable",
    "BusinessRule",
    "RolePermissionMatrix",
    # Stage 3
    "SchemaGenerationOutput",
    "UISchema",
    "UIComponent",
    "APISchema",
    "APIEndpointSchema",
    "DatabaseSchema",
    "AuthRules",
    # Stage 4
    "RefinementOutput",
    "CrossLayerConflict",
    "ConsistencyCheck",
    # Pipeline State
    "PipelineState",
    "StageExecutionLog",
]