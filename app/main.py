"""
Software Generation Compiler - FastAPI Entry Point

This is the main application file that orchestrates the 5-stage pipeline
for converting product prompts into validated, executable configurations.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from app.core import get_settings
from app.pipeline.stage1_extractor import create_intent_extractor
from app.pipeline.stage2_designer import create_system_designer
from app.pipeline.manager import create_pipeline_manager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Note: We defer validation to when LLM is actually used, to allow testing/development
# without requiring a real API key. Validation happens in LLMClient.__init__()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description="A sophisticated compiler pipeline for converting product prompts into application configurations"
)


# Request/Response models
class CompileRequest(BaseModel):
    """Request model for compilation."""
    prompt: str
    stages: Optional[list] = None  # If None, run all stages (1-5)
    verbose: Optional[bool] = False


class CompileResponse(BaseModel):
    """Response model for compilation."""
    success: bool
    pipeline_id: str
    message: str
    data: Optional[dict] = None
    errors: Optional[list] = None


# Routes
@app.get("/")
def read_root():
    return {"message": "Welcome to the Software Compiler API!"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.APP_VERSION}


@app.post("/compile", response_model=CompileResponse)
async def compile_prompt(request: CompileRequest):
    """
    Main compilation endpoint - Full 5-stage pipeline.
    
    Converts a product prompt through the complete pipeline:
    1. Intent Extraction
    2. System Design
    3. Schema Generation (UI, API, DB, Auth)
    4. Refinement (Cross-layer consistency)
    5. Validation & Self-Healing
    
    Args:
        request: CompileRequest with prompt, optional stages list, and verbose flag
        
    Returns:
        CompileResponse with pipeline_id, execution logs, and final schemas
    """
    try:
        logger.info(f"Received compilation request (prompt length: {len(request.prompt)})")
        
        # Create pipeline manager and execute
        manager = create_pipeline_manager()
        pipeline_state = await manager.compile(
            prompt=request.prompt,
            stages=request.stages,
            verbose=request.verbose
        )
        
        # Prepare response data
        response_data = {
            "pipeline_id": pipeline_state.pipeline_id,
            "success": pipeline_state.success,
            "total_duration_ms": pipeline_state.total_duration_ms,
            "total_tokens_used": pipeline_state.total_tokens_used,
            "total_cost_estimated_usd": pipeline_state.total_cost_estimated_usd,
            "repair_attempts": pipeline_state.repair_attempts,
            "stage_logs": [
                {
                    "stage_number": log.stage_number,
                    "stage_name": log.stage_name,
                    "status": log.status,
                    "duration_ms": log.duration_ms,
                    "error_message": log.error_message
                }
                for log in pipeline_state.stage_logs
            ]
        }
        
        # Include final schemas if successful
        if pipeline_state.success and pipeline_state.stage3_output:
            response_data["final_schemas"] = {
                "ui_schema": pipeline_state.stage3_output.ui_schema.model_dump(),
                "api_schema": pipeline_state.stage3_output.api_schema.model_dump(),
                "database_schema": pipeline_state.stage3_output.database_schema.model_dump(),
                "auth_rules": pipeline_state.stage3_output.auth_rules.model_dump()
            }
        
        # Include refinement data if available
        if pipeline_state.stage4_output:
            response_data["refinement_metrics"] = pipeline_state.stage4_output.metrics.model_dump()
        
        return CompileResponse(
            success=pipeline_state.success,
            pipeline_id=pipeline_state.pipeline_id,
            message="Compilation completed successfully" if pipeline_state.success else f"Compilation failed: {pipeline_state.failure_reason}",
            data=response_data,
            errors=[log.error_message for log in pipeline_state.stage_logs if log.error_message]
        )
        
    except Exception as e:
        logger.error(f"Compilation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Compilation failed: {str(e)}"
        )


@app.post("/compile/stage1")
async def stage1_only(request: CompileRequest):
    """Run only Stage 1 (Intent Extraction)."""
    try:
        intent_extractor = create_intent_extractor()
        intent = intent_extractor.extract_intent(request.prompt)
        
        return CompileResponse(
            success=True,
            pipeline_id=f"pipeline_{intent.prompt_hash}",
            message="Stage 1 completed successfully",
            data={"stage1_intent": intent.model_dump()}
        )
        
    except Exception as e:
        logger.error(f"Stage 1 failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compile/stage1_stage2")
async def stages_1_2(request: CompileRequest):
    """Run Stages 1-2 (Intent Extraction + System Design)."""
    try:
        # Stage 1
        intent_extractor = create_intent_extractor()
        intent = intent_extractor.extract_intent(request.prompt)
        
        # Stage 2
        designer = create_system_designer()
        blueprint = designer.design_system(intent)
        
        return CompileResponse(
            success=True,
            pipeline_id=f"pipeline_{intent.prompt_hash}",
            message="Stages 1-2 completed successfully",
            data={
                "stage1_intent": intent.model_dump(),
                "stage2_blueprint": blueprint.model_dump()
            }
        )
        
    except Exception as e:
        logger.error(f"Stages 1-2 failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    port = int(settings.DEBUG and 8001 or 8000)
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
