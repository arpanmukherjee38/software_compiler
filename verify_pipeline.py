#!/usr/bin/env python3
"""
Pipeline Verification Script

Tests the complete 5-stage compilation pipeline without requiring an API key.
Validates all components are integrated correctly.
"""

import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_imports():
    """Test all module imports."""
    logger.info("=" * 60)
    logger.info("Testing Imports...")
    logger.info("=" * 60)
    
    try:
        from app.core import get_settings, get_llm_client
        logger.info("✓ Core modules imported")
        
        from app.schemas.stage1_intent import IntentExtraction
        from app.schemas.stage2_design import SystemDesignBlueprint
        from app.schemas.stage3_generation import SchemaGenerationOutput
        from app.schemas.stage4_refinement import RefinementOutput
        from app.schemas.pipeline_state import PipelineState
        logger.info("✓ All schema models imported")
        
        from app.pipeline.stage1_extractor import create_intent_extractor
        from app.pipeline.stage2_designer import create_system_designer
        from app.pipeline.stage3_generator import create_schema_generator
        from app.pipeline.stage4_refiner import create_cross_layer_refiner
        logger.info("✓ All pipeline stages imported")
        
        from app.engine.runtime_proof import RuntimeProof
        from app.engine.repair import RepairEngine
        from app.pipeline.manager import PipelineManager
        logger.info("✓ All verification/repair modules imported")
        
        from app.main import app
        logger.info("✓ FastAPI application imported")
        
        return True
    
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_pipeline_manager():
    """Test PipelineManager instantiation."""
    logger.info("\n" + "=" * 60)
    logger.info("Testing PipelineManager...")
    logger.info("=" * 60)
    
    try:
        from app.pipeline.manager import create_pipeline_manager
        
        manager = create_pipeline_manager()
        logger.info(f"✓ PipelineManager created: {manager.__class__.__name__}")
        
        assert hasattr(manager, 'compile'), "compile method missing"
        logger.info("✓ compile() method exists")
        
        assert hasattr(manager, 'pipeline_id'), "pipeline_id attribute missing"
        logger.info("✓ pipeline_id attribute exists")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ PipelineManager test failed: {e}")
        return False


def test_runtime_proof():
    """Test RuntimeProof functionality."""
    logger.info("\n" + "=" * 60)
    logger.info("Testing RuntimeProof (SQLite)...")
    logger.info("=" * 60)
    
    try:
        from app.engine.runtime_proof import RuntimeProof
        
        # Test with valid DDL
        valid_ddl = [
            "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)",
            "CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER, FOREIGN KEY(user_id) REFERENCES users(id))"
        ]
        
        success, error, failed = RuntimeProof.verify_ddl(valid_ddl)
        assert success, f"Valid DDL failed: {error}"
        logger.info("✓ Valid DDL executed successfully")
        
        # Test with invalid DDL
        invalid_ddl = [
            "CREATE TABLE test (id INT"  # Missing closing paren
        ]
        
        success, error, failed = RuntimeProof.verify_ddl(invalid_ddl)
        assert not success, "Invalid DDL should have failed"
        assert error is not None, "Error message should be present"
        logger.info(f"✓ Invalid DDL correctly rejected: {error[:50]}...")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ RuntimeProof test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_repair_engine():
    """Test RepairEngine instantiation."""
    logger.info("\n" + "=" * 60)
    logger.info("Testing RepairEngine...")
    logger.info("=" * 60)
    
    try:
        from app.engine.repair import create_repair_engine
        
        engine = create_repair_engine()
        logger.info(f"✓ RepairEngine created: {engine.__class__.__name__}")
        
        assert hasattr(engine, 'repair_schema'), "repair_schema method missing"
        logger.info("✓ repair_schema() method exists")
        
        assert hasattr(engine, 'repair_history'), "repair_history attribute missing"
        logger.info("✓ repair_history attribute exists")
        
        # Verify history is initially empty
        assert engine.repair_history == [], "repair_history should start empty"
        logger.info("✓ repair_history initialized correctly")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ RepairEngine test failed: {e}")
        return False


def test_fastapi_routes():
    """Test FastAPI application routes."""
    logger.info("\n" + "=" * 60)
    logger.info("Testing FastAPI Routes...")
    logger.info("=" * 60)
    
    try:
        from app.main import app
        
        # Check for required routes
        route_names = [route.path for route in app.routes]
        
        required_routes = ["/health", "/compile", "/docs"]
        for route in required_routes:
            assert route in route_names, f"Missing route: {route}"
            logger.info(f"✓ Route exists: {route}")
        
        logger.info(f"✓ Total routes registered: {len(app.routes)}")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ FastAPI route test failed: {e}")
        return False


def test_pydantic_models():
    """Test Pydantic model instantiation."""
    logger.info("\n" + "=" * 60)
    logger.info("Testing Pydantic Models...")
    logger.info("=" * 60)
    
    try:
        from app.schemas.pipeline_state import PipelineState, StageExecutionLog, StageStatus
        from datetime import datetime
        import hashlib
        
        # Create a simple pipeline state
        log = StageExecutionLog(
            stage_number=1,
            stage_name="Test Stage",
            status=StageStatus.COMPLETED,
            duration_ms=1000
        )
        logger.info("✓ StageExecutionLog created")
        
        # Generate required fields
        prompt = "test prompt"
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()[:16]
        created_at = datetime.utcnow().isoformat() + "Z"
        
        state = PipelineState(
            pipeline_id="test_pipeline",
            original_prompt=prompt,
            prompt_hash=prompt_hash,
            created_at=created_at,
            stage_logs=[log]
        )
        logger.info("✓ PipelineState created")
        
        # Test serialization
        state_dict = state.model_dump()
        logger.info(f"✓ PipelineState serialized ({len(state_dict)} fields)")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Pydantic model test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verification tests."""
    logger.info("\n" + "#" * 60)
    logger.info("PIPELINE INTEGRATION VERIFICATION")
    logger.info("#" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("PipelineManager", test_pipeline_manager),
        ("RuntimeProof", test_runtime_proof),
        ("RepairEngine", test_repair_engine),
        ("FastAPI Routes", test_fastapi_routes),
        ("Pydantic Models", test_pydantic_models),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Unexpected error in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("VERIFICATION SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        logger.info(f"{test_name:.<40} {status}")
    
    logger.info("-" * 60)
    logger.info(f"TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("=" * 60)
        logger.info("✅ ALL TESTS PASSED - Pipeline is ready!")
        logger.info("=" * 60)
        return 0
    else:
        logger.error("=" * 60)
        logger.error("❌ SOME TESTS FAILED - Please review errors above")
        logger.error("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
