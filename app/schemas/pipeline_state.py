"""
Pipeline State Management Data Contracts

Tracks the overall state and execution progress of the compilation pipeline.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class StageStatus(str, Enum):
    """Status of a pipeline stage."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRY = "retry"


class ExecutionStatus(str, Enum):
    """Overall execution status."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED_SUCCESS = "completed_success"
    COMPLETED_WITH_WARNINGS = "completed_with_warnings"
    FAILED = "failed"
    ABORTED = "aborted"


class StageExecutionLog(BaseModel):
    """
    Execution log for a single pipeline stage.
    """
    stage_number: int = Field(..., description="Stage number (1-5)")
    stage_name: str = Field(..., description="Stage name")
    status: StageStatus = Field(default=StageStatus.NOT_STARTED, description="Current status")
    
    # Timing
    start_time: Optional[str] = Field(None, description="ISO 8601 start timestamp")
    end_time: Optional[str] = Field(None, description="ISO 8601 end timestamp")
    duration_ms: Optional[float] = Field(None, description="Duration in milliseconds")
    
    # Execution details
    retries_triggered: int = Field(default=0, description="Number of retries executed")
    input_hash: Optional[str] = Field(None, description="Hash of input to this stage")
    output_hash: Optional[str] = Field(None, description="Hash of output from this stage")
    
    # Errors and warnings
    errors: List[str] = Field(default_factory=list, description="Any errors encountered")
    warnings: List[str] = Field(default_factory=list, description="Any warnings generated")
    
    # Tracking
    model_used: Optional[str] = Field(None, description="LLM model used in this stage")
    tokens_used: Optional[int] = Field(None, description="Estimated tokens consumed")
    
    # Details
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional stage-specific details")
    
    class Config:
        use_enum_values = True


class PipelineState(BaseModel):
    """
    Complete state of the compilation pipeline.
    
    Tracks the progression of a single compilation run from Stage 1 through Stage 5.
    """
    # Metadata
    pipeline_id: str = Field(..., description="Unique pipeline execution ID")
    execution_status: ExecutionStatus = Field(
        default=ExecutionStatus.NOT_STARTED,
        description="Overall execution status"
    )
    
    # Input
    original_prompt: str = Field(..., description="Original user prompt")
    prompt_hash: str = Field(..., description="Hash of the original prompt")
    
    # Stage outputs (intermediate)
    stage1_output: Optional[Any] = Field(None, description="Stage 1: Intent Extraction output")
    stage2_output: Optional[Any] = Field(None, description="Stage 2: System Design Blueprint output")
    stage3_output: Optional[Any] = Field(None, description="Stage 3: Schema Generation output")
    stage4_output: Optional[Any] = Field(None, description="Stage 4: Refinement output")
    stage5_output: Optional[Any] = Field(None, description="Stage 5: Validation result output")
    
    # Execution logs for each stage
    stage_logs: List[StageExecutionLog] = Field(default_factory=list, description="Execution logs for all stages")
    
    # Overall metrics
    total_duration_ms: Optional[float] = Field(None, description="Total pipeline execution time in ms")
    total_tokens_used: int = Field(default=0, description="Total tokens used across all stages")
    total_cost_estimated_usd: float = Field(default=0.0, description="Estimated total cost in USD")
    
    # Repair loop tracking
    repair_loop_triggered: bool = Field(default=False, description="Whether repair loop was activated")
    repair_attempts: int = Field(default=0, description="Number of repair attempts")
    repair_history: List[Dict[str, Any]] = Field(default_factory=list, description="History of repair attempts")
    
    # Final status
    success: bool = Field(default=False, description="Whether pipeline execution was successful")
    failure_reason: Optional[str] = Field(None, description="Reason for failure if applicable")
    warnings: List[str] = Field(default_factory=list, description="General warnings from pipeline")
    
    # Timestamps
    created_at: str = Field(..., description="ISO 8601 creation timestamp")
    started_at: Optional[str] = Field(None, description="ISO 8601 start timestamp")
    completed_at: Optional[str] = Field(None, description="ISO 8601 completion timestamp")
    
    # Additional context
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        use_enum_values = True
