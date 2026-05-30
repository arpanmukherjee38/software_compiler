"""
Stage 4: Refinement & Cross-Layer Consistency Data Contracts

Validates cross-layer structural integrity and identifies conflicts
between UI, API, Database, and Auth layers.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ConflictSeverity(str, Enum):
    """Severity levels for conflicts."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ConflictType(str, Enum):
    """Types of conflicts that can be detected."""
    MISSING_API_ENDPOINT = "missing_api_endpoint"
    MISSING_DATABASE_COLUMN = "missing_database_column"
    TYPE_MISMATCH = "type_mismatch"
    MISSING_UI_COMPONENT = "missing_ui_component"
    PERMISSION_INCONSISTENCY = "permission_inconsistency"
    INVALID_RELATIONSHIP = "invalid_relationship"
    ORPHANED_FIELD = "orphaned_field"
    MISSING_VALIDATION = "missing_validation"
    ROLE_MAPPING_ERROR = "role_mapping_error"
    DATA_INTEGRITY_ISSUE = "data_integrity_issue"
    CIRCULAR_DEPENDENCY = "circular_dependency"
    AUTH_CONFLICT = "auth_conflict"
    OTHER = "other"


class CrossLayerConflict(BaseModel):
    """
    Represents a detected conflict or inconsistency between layers.
    """
    conflict_id: str = Field(..., description="Unique conflict ID")
    type: ConflictType = Field(..., description="Type of conflict")
    severity: ConflictSeverity = Field(..., description="Severity level")
    
    # Description
    description: str = Field(..., description="Description of the conflict")
    affected_layers: List[str] = Field(
        ...,
        description="Affected layers (ui, api, database, auth)"
    )
    affected_components: List[str] = Field(
        default_factory=list,
        description="Specific components involved"
    )
    
    # Details
    root_cause: Optional[str] = Field(None, description="Root cause analysis")
    suggested_fix: Optional[str] = Field(None, description="Suggested fix or resolution")
    
    # References
    source_layer: str = Field(..., description="Layer where conflict originates")
    target_layer: Optional[str] = Field(None, description="Layer where conflict manifests")
    
    # Tracking
    auto_resolvable: bool = Field(default=False, description="Whether conflict can be auto-resolved")
    requires_user_input: bool = Field(default=False, description="Whether user input is required to resolve")


class ConsistencyCheck(BaseModel):
    """
    Result of a single consistency check between two layers.
    """
    check_id: str = Field(..., description="Unique check ID")
    check_name: str = Field(..., description="Name of the check (e.g., 'API_to_Database_Mapping')")
    source_layer: str = Field(..., description="Source layer being checked")
    target_layer: str = Field(..., description="Target layer being validated against")
    
    passed: bool = Field(..., description="Whether check passed")
    coverage_percentage: float = Field(
        default=0.0,
        ge=0.0,
        le=100.0,
        description="Percentage of items that passed validation"
    )
    
    items_checked: int = Field(default=0, description="Number of items checked")
    items_failed: int = Field(default=0, description="Number of items that failed")
    
    conflicts_found: List[CrossLayerConflict] = Field(
        default_factory=list,
        description="Conflicts detected in this check"
    )
    notes: Optional[str] = Field(None, description="Additional notes about the check")


class RefinementMetrics(BaseModel):
    """
    Metrics about the refinement process.
    """
    total_checks: int = Field(default=0, description="Total consistency checks performed")
    checks_passed: int = Field(default=0, description="Number of checks that passed")
    checks_failed: int = Field(default=0, description="Number of checks that failed")
    
    total_conflicts: int = Field(default=0, description="Total conflicts identified")
    critical_conflicts: int = Field(default=0, description="Critical severity conflicts")
    high_conflicts: int = Field(default=0, description="High severity conflicts")
    medium_conflicts: int = Field(default=0, description="Medium severity conflicts")
    low_conflicts: int = Field(default=0, description="Low severity conflicts")
    
    overall_consistency_score: float = Field(
        default=0.0,
        ge=0.0,
        le=100.0,
        description="Overall consistency score (0-100%)"
    )
    is_consistent: bool = Field(default=False, description="Whether system passed all checks")


class RefinementOutput(BaseModel):
    """
    Stage 4 Output: Complete cross-layer consistency analysis.
    
    This stage validates that all layers are structurally consistent and
    identifies any conflicts that need resolution.
    """
    refinement_id: str = Field(..., description="Unique refinement ID")
    
    # Inputs
    generation_id: str = Field(..., description="Generation ID from Stage 3")
    
    # Consistency checks
    consistency_checks: List[ConsistencyCheck] = Field(
        default_factory=list,
        description="All consistency checks performed"
    )
    
    # Conflicts
    conflicts: List[CrossLayerConflict] = Field(
        default_factory=list,
        description="All conflicts identified"
    )
    
    # Metrics
    metrics: RefinementMetrics = Field(
        default_factory=RefinementMetrics,
        description="Metrics about the refinement"
    )
    
    # Resolution status
    all_conflicts_resolved: bool = Field(
        default=False,
        description="Whether all conflicts have been resolved"
    )
    unresolved_conflicts: List[str] = Field(
        default_factory=list,
        description="IDs of unresolved conflicts"
    )
    
    # Details
    layer_compatibility_matrix: Dict[str, Dict[str, bool]] = Field(
        default_factory=dict,
        description="Compatibility matrix between layers"
    )
    
    # Recommendations
    recommendations: List[str] = Field(
        default_factory=list,
        description="Recommendations for improving consistency"
    )
    
    # Timestamp
    refinement_timestamp: str = Field(..., description="Timestamp of refinement")
    
    class Config:
        use_enum_values = True
