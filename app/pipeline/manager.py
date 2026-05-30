"""
Pipeline Manager: Central Orchestrator

Coordinates all 5 stages of the compilation pipeline:
1. Intent Extraction
2. System Design
3. Schema Generation (parallel)
4. Cross-Layer Refinement
5. Validation & Self-Healing

Tracks execution state, metrics, and costs throughout.
"""

import logging
import time
import hashlib
from datetime import datetime
from typing import Optional, Dict, Any, List

from app.core import get_settings
from app.schemas.stage1_intent import IntentExtraction
from app.schemas.stage2_design import SystemDesignBlueprint
from app.schemas.stage3_generation import SchemaGenerationOutput
from app.schemas.stage4_refinement import RefinementOutput
from app.schemas.pipeline_state import (
    PipelineState,
    StageExecutionLog,
    StageStatus,
    ExecutionStatus
)

from app.pipeline.stage1_extractor import create_intent_extractor
from app.pipeline.stage2_designer import create_system_designer
from app.pipeline.stage3_generator import create_schema_generator
from app.pipeline.stage4_refiner import create_cross_layer_refiner
from app.engine.runtime_proof import RuntimeProof
from app.engine.repair import create_repair_engine

logger = logging.getLogger(__name__)


class PipelineManager:
    """
    Orchestrates all 5 compilation stages in sequence.
    
    Manages state passing, error handling, metrics, and cost tracking.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.pipeline_id: Optional[str] = None
        self.state: Optional[PipelineState] = None
        self.total_tokens_used = 0
        self.total_cost_estimated_usd = 0.0
    
    async def compile(
        self,
        prompt: str,
        stages: Optional[List[int]] = None,
        verbose: bool = False
    ) -> PipelineState:
        """
        Run the full compilation pipeline.
        
        Args:
            prompt: Product requirement prompt
            stages: List of stages to execute (default: [1,2,3,4,5])
            verbose: Enable verbose logging
            
        Returns:
            Complete PipelineState with all results
        """
        # Initialize pipeline
        self.pipeline_id = self._generate_pipeline_id(prompt)
        stages = stages or [1, 2, 3, 4, 5]
        
        logger.info(f"Starting pipeline {self.pipeline_id}")
        logger.info(f"Executing stages: {stages}")
        
        self.state = PipelineState(
            pipeline_id=self.pipeline_id,
            prompt=prompt,
            total_duration_ms=0,
            total_tokens_used=0,
            total_cost_estimated_usd=0.0,
            stage_logs=[],
            success=False,
            failure_reason=None,
            repair_attempts=0
        )
        
        start_time = time.time()
        
        try:
            # Stage 1: Intent Extraction
            if 1 in stages:
                await self._run_stage_1(prompt, verbose)
                if not self.state.success and self.state.stage_logs[0].status == StageStatus.FAILED:
                    self.state.failure_reason = f"Stage 1 failed: {self.state.stage_logs[0].error_message}"
                    return self._finalize_state(start_time)
            
            # Stage 2: System Design
            if 2 in stages:
                if not self.state.stage_logs or self.state.stage_logs[0].status == StageStatus.COMPLETED:
                    await self._run_stage_2(verbose)
                    if not self.state.success and len(self.state.stage_logs) > 1 and self.state.stage_logs[1].status == StageStatus.FAILED:
                        self.state.failure_reason = f"Stage 2 failed: {self.state.stage_logs[1].error_message}"
                        return self._finalize_state(start_time)
            
            # Stage 3: Schema Generation
            if 3 in stages:
                if not self.state.success and (len(self.state.stage_logs) < 2 or self.state.stage_logs[1].status == StageStatus.COMPLETED):
                    await self._run_stage_3(verbose)
                    if not self.state.success and len(self.state.stage_logs) > 2 and self.state.stage_logs[2].status == StageStatus.FAILED:
                        self.state.failure_reason = f"Stage 3 failed: {self.state.stage_logs[2].error_message}"
                        return self._finalize_state(start_time)
            
            # Stage 4: Cross-Layer Refinement
            if 4 in stages:
                if not self.state.success and (len(self.state.stage_logs) < 3 or self.state.stage_logs[2].status == StageStatus.COMPLETED):
                    await self._run_stage_4(verbose)
                    if not self.state.success and len(self.state.stage_logs) > 3 and self.state.stage_logs[3].status == StageStatus.FAILED:
                        self.state.failure_reason = f"Stage 4 failed: {self.state.stage_logs[3].error_message}"
                        return self._finalize_state(start_time)
            
            # Stage 5: Validation & Self-Healing
            if 5 in stages:
                if not self.state.success and (len(self.state.stage_logs) < 4 or self.state.stage_logs[3].status == StageStatus.COMPLETED):
                    await self._run_stage_5(verbose)
            
            # Mark as successful if all executed stages passed
            self.state.success = all(
                log.status == StageStatus.COMPLETED 
                for log in self.state.stage_logs
            )
            
        except Exception as e:
            logger.error(f"Pipeline execution error: {str(e)}", exc_info=True)
            self.state.success = False
            self.state.failure_reason = f"Pipeline error: {str(e)}"
        
        return self._finalize_state(start_time)
    
    async def _run_stage_1(self, prompt: str, verbose: bool) -> None:
        """Execute Stage 1: Intent Extraction"""
        logger.info("Executing Stage 1: Intent Extraction")
        stage_start = time.time()
        
        try:
            extractor = create_intent_extractor()
            intent = extractor.extract_intent(prompt)
            
            stage_duration = (time.time() - stage_start) * 1000  # ms
            
            log = StageExecutionLog(
                stage_number=1,
                stage_name="Intent Extraction",
                status=StageStatus.COMPLETED,
                duration_ms=stage_duration,
                tokens_used=0,  # Would track from LLM
                cost_usd=0.0    # Would calculate from tokens
            )
            
            self.state.stage_logs.append(log)
            self.state.stage1_output = intent
            
            if verbose:
                logger.info(f"Stage 1 complete: {intent.application_name}")
        
        except Exception as e:
            logger.error(f"Stage 1 failed: {str(e)}", exc_info=True)
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=1,
                stage_name="Intent Extraction",
                status=StageStatus.FAILED,
                duration_ms=stage_duration,
                error_message=str(e)
            )
            
            self.state.stage_logs.append(log)
            self.state.success = False
    
    async def _run_stage_2(self, verbose: bool) -> None:
        """Execute Stage 2: System Design"""
        logger.info("Executing Stage 2: System Design")
        stage_start = time.time()
        
        try:
            if not self.state.stage1_output:
                raise ValueError("Stage 1 output required for Stage 2")
            
            designer = create_system_designer()
            blueprint = designer.design_system(self.state.stage1_output)
            
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=2,
                stage_name="System Design",
                status=StageStatus.COMPLETED,
                duration_ms=stage_duration,
                tokens_used=0,
                cost_usd=0.0
            )
            
            self.state.stage_logs.append(log)
            self.state.stage2_output = blueprint
            
            if verbose:
                logger.info(f"Stage 2 complete: {len(blueprint.pages)} pages designed")
        
        except Exception as e:
            logger.error(f"Stage 2 failed: {str(e)}", exc_info=True)
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=2,
                stage_name="System Design",
                status=StageStatus.FAILED,
                duration_ms=stage_duration,
                error_message=str(e)
            )
            
            self.state.stage_logs.append(log)
            self.state.success = False
    
    async def _run_stage_3(self, verbose: bool) -> None:
        """Execute Stage 3: Schema Generation"""
        logger.info("Executing Stage 3: Schema Generation")
        stage_start = time.time()
        
        try:
            if not self.state.stage2_output:
                raise ValueError("Stage 2 output required for Stage 3")
            
            generator = create_schema_generator()
            schemas = await generator.generate(self.state.stage2_output)
            
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=3,
                stage_name="Schema Generation",
                status=StageStatus.COMPLETED,
                duration_ms=stage_duration,
                tokens_used=0,
                cost_usd=0.0
            )
            
            self.state.stage_logs.append(log)
            self.state.stage3_output = schemas
            
            if verbose:
                logger.info(f"Stage 3 complete: UI, API, DB, Auth schemas generated")
        
        except Exception as e:
            logger.error(f"Stage 3 failed: {str(e)}", exc_info=True)
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=3,
                stage_name="Schema Generation",
                status=StageStatus.FAILED,
                duration_ms=stage_duration,
                error_message=str(e)
            )
            
            self.state.stage_logs.append(log)
            self.state.success = False
    
    async def _run_stage_4(self, verbose: bool) -> None:
        """Execute Stage 4: Cross-Layer Refinement"""
        logger.info("Executing Stage 4: Cross-Layer Refinement")
        stage_start = time.time()
        
        try:
            if not self.state.stage3_output:
                raise ValueError("Stage 3 output required for Stage 4")
            
            refiner = create_cross_layer_refiner()
            refinement = refiner.refine(self.state.stage3_output)
            
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=4,
                stage_name="Cross-Layer Refinement",
                status=StageStatus.COMPLETED,
                duration_ms=stage_duration,
                tokens_used=0,
                cost_usd=0.0
            )
            
            self.state.stage_logs.append(log)
            self.state.stage4_output = refinement
            
            if verbose:
                logger.info(f"Stage 4 complete: {refinement.metrics.total_conflicts} conflicts detected")
        
        except Exception as e:
            logger.error(f"Stage 4 failed: {str(e)}", exc_info=True)
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=4,
                stage_name="Cross-Layer Refinement",
                status=StageStatus.FAILED,
                duration_ms=stage_duration,
                error_message=str(e)
            )
            
            self.state.stage_logs.append(log)
            self.state.success = False
    
    async def _run_stage_5(self, verbose: bool) -> None:
        """Execute Stage 5: Validation & Self-Healing"""
        logger.info("Executing Stage 5: Validation & Self-Healing")
        stage_start = time.time()
        
        try:
            if not self.state.stage3_output:
                raise ValueError("Stage 3 output required for Stage 5")
            
            # Tier 1: Runtime Proof (SQLite execution)
            logger.info("Tier 1: Runtime Proof - executing DDL")
            db_schema = self.state.stage3_output.database_schema
            success, error_msg, failed_stmt = RuntimeProof.verify_ddl(db_schema.ddl_statements)
            
            if success:
                logger.info("✓ DDL execution successful")
                self.state.stage5_validation_passed = True
            else:
                logger.warning(f"DDL execution failed: {error_msg}")
                
                # Tier 3: Repair Loop
                logger.info("Tier 3: Attempting repair")
                repair_engine = create_repair_engine()
                repair_success, repaired_schema, repairs = repair_engine.repair_schema(
                    database_schema=db_schema,
                    error_message=error_msg,
                    failed_statement=failed_stmt,
                    max_retries=2
                )
                
                self.state.repair_attempts = len(repairs)
                
                if repair_success and repaired_schema:
                    logger.info(f"✓ Schema repaired in {len(repairs)} attempt(s)")
                    self.state.stage3_output.database_schema = repaired_schema
                    self.state.stage5_validation_passed = True
                else:
                    logger.error("Schema repair exhausted all attempts")
                    self.state.stage5_validation_passed = False
            
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=5,
                stage_name="Validation & Self-Healing",
                status=StageStatus.COMPLETED if self.state.stage5_validation_passed else StageStatus.FAILED,
                duration_ms=stage_duration,
                tokens_used=0,
                cost_usd=0.0
            )
            
            self.state.stage_logs.append(log)
            
            if verbose:
                logger.info(f"Stage 5 complete: validation_passed={self.state.stage5_validation_passed}")
        
        except Exception as e:
            logger.error(f"Stage 5 failed: {str(e)}", exc_info=True)
            stage_duration = (time.time() - stage_start) * 1000
            
            log = StageExecutionLog(
                stage_number=5,
                stage_name="Validation & Self-Healing",
                status=StageStatus.FAILED,
                duration_ms=stage_duration,
                error_message=str(e)
            )
            
            self.state.stage_logs.append(log)
            self.state.success = False
    
    def _finalize_state(self, start_time: float) -> PipelineState:
        """Finalize the pipeline state with final metrics."""
        end_time = time.time()
        self.state.total_duration_ms = int((end_time - start_time) * 1000)
        self.state.timestamp_completed = datetime.utcnow().isoformat() + "Z"
        
        # Calculate total tokens and cost
        self.state.total_tokens_used = sum(log.tokens_used for log in self.state.stage_logs)
        self.state.total_cost_estimated_usd = sum(log.cost_usd for log in self.state.stage_logs)
        
        logger.info(
            f"Pipeline {self.pipeline_id} completed in {self.state.total_duration_ms}ms "
            f"(success={self.state.success})"
        )
        
        return self.state
    
    def _generate_pipeline_id(self, prompt: str) -> str:
        """Generate unique pipeline ID based on prompt hash."""
        hash_obj = hashlib.sha256(prompt.encode())
        return f"pipeline_{hash_obj.hexdigest()[:12]}"


def create_pipeline_manager() -> PipelineManager:
    """Factory function to create a PipelineManager instance."""
    return PipelineManager()
