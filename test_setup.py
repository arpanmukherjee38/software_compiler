"""
Quick Test/Demo Script - Software Generation Compiler

This script validates that the core data models and Stage 1-2 implementations work correctly.
"""

import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.schemas.stage1_intent import IntentExtraction, Entity, Feature, Requirement, Ambiguity, FeatureType
from app.schemas.stage2_design import SystemDesignBlueprint, PageDefinition, PageType
from app.core.config import Settings


def test_pydantic_models():
    """Test that all Pydantic models can be instantiated and serialized."""
    print("=" * 80)
    print("TESTING PYDANTIC DATA MODELS")
    print("=" * 80)
    
    # Test Entity model
    entity = Entity(
        name="User",
        description="Application user with authentication",
        properties=["id", "email", "password_hash", "role", "created_at"],
        relationships={"Profile": "one-to-one", "Orders": "one-to-many"}
    )
    print("\n✓ Entity model works:")
    print(f"  - {entity.name}: {entity.description}")
    
    # Test Feature model
    feature = Feature(
        name="Authentication",
        type=FeatureType.AUTHENTICATION,
        description="User login with email and password",
        priority=10,
        dependencies=[],
        tags=["security", "core"]
    )
    print("\n✓ Feature model works:")
    print(f"  - {feature.name}: {feature.description}")
    
    # Test Ambiguity model
    ambiguity = Ambiguity(
        description="Should we support OAuth?",
        affected_components=["auth_system"],
        suggested_assumption="Initial version uses email/password only",
        confidence=0.8
    )
    print("\n✓ Ambiguity model works:")
    print(f"  - {ambiguity.description}")
    print(f"    Assumption: {ambiguity.suggested_assumption}")
    
    # Test IntentExtraction model
    intent = IntentExtraction(
        prompt_hash="abc123",
        application_name="Simple CRM",
        application_description="A basic customer relationship management system",
        core_entities=[entity],
        features=[feature],
        requirements=[
            Requirement(
                id="req_1",
                text="Users must be able to log in",
                type="functional",
                resolved=True
            )
        ],
        identified_roles=["admin", "user"],
        ambiguities=[ambiguity],
        assumptions_logged=["Email/password auth only"],
        extraction_confidence=0.95
    )
    print("\n✓ IntentExtraction model works:")
    print(f"  - Application: {intent.application_name}")
    print(f"  - Entities: {len(intent.core_entities)}")
    print(f"  - Features: {len(intent.features)}")
    print(f"  - Roles: {', '.join(intent.identified_roles)}")
    
    # Test JSON serialization
    intent_json = intent.model_dump_json(indent=2)
    print(f"\n✓ IntentExtraction serializes to JSON ({len(intent_json)} chars)")
    
    # Test deserialization
    intent_restored = IntentExtraction.model_validate_json(intent_json)
    print(f"✓ IntentExtraction deserializes from JSON correctly")
    assert intent_restored.application_name == intent.application_name
    
    print("\n✓ ALL PYDANTIC MODELS WORK CORRECTLY!")
    return True


def test_settings():
    """Test that configuration works."""
    print("\n" + "=" * 80)
    print("TESTING CONFIGURATION")
    print("=" * 80)
    
    settings = Settings()
    
    print(f"\n✓ Settings loaded:")
    print(f"  - Sonnet Model: {settings.MODEL_SONNET}")
    print(f"  - Haiku Model: {settings.MODEL_HAIKU}")
    print(f"  - Max Stage 1 Tokens: {settings.MAX_TOKENS_STAGE1}")
    print(f"  - Max Stage 2 Tokens: {settings.MAX_TOKENS_STAGE2}")
    print(f"  - Temperature (Reasoning): {settings.TEMPERATURE_REASONING}")
    print(f"  - Temperature (Structured): {settings.TEMPERATURE_STRUCTURED}")
    
    # Check for API key
    api_key_present = bool(settings.ANTHROPIC_API_KEY)
    if api_key_present:
        print(f"\n✓ ANTHROPIC_API_KEY is configured")
    else:
        print(f"\n⚠ WARNING: ANTHROPIC_API_KEY not configured")
        print(f"  Set it in .env file: ANTHROPIC_API_KEY=sk-...")
    
    return True


def test_imports():
    """Test that all critical imports work."""
    print("\n" + "=" * 80)
    print("TESTING IMPORTS")
    print("=" * 80)
    
    try:
        print("\nTesting core imports...")
        from app.core import get_settings, get_llm_client
        print("  ✓ Core configuration imports")
        
        print("\nTesting schema imports...")
        from app.schemas import (
            IntentExtraction, SystemDesignBlueprint,
            SchemaGenerationOutput, RefinementOutput, PipelineState
        )
        print("  ✓ All schema imports")
        
        print("\nTesting pipeline imports...")
        from app.pipeline.stage1_extractor import create_intent_extractor
        from app.pipeline.stage2_designer import create_system_designer
        print("  ✓ Pipeline stage imports")
        
        print("\n✓ ALL IMPORTS SUCCESSFUL!")
        return True
        
    except ImportError as e:
        print(f"\n✗ Import failed: {e}")
        return False


def test_fastapi_app():
    """Test that FastAPI app can be created."""
    print("\n" + "=" * 80)
    print("TESTING FASTAPI APPLICATION")
    print("=" * 80)
    
    try:
        from app.main import app
        print(f"\n✓ FastAPI app created successfully")
        print(f"  - Title: {app.title}")
        print(f"  - Version: {app.version}")
        print(f"  - Routes: {len(app.routes)}")
        
        # List routes
        print(f"\n  Available routes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                print(f"    - {route.path}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ FastAPI app creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  SOFTWARE GENERATION COMPILER - VALIDATION TEST".center(78) + "║")
    print("║" + "  Stage 1 & 2 Implementation + Data Model Verification".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "=" * 78 + "╝")
    
    results = []
    
    # Run tests
    results.append(("Pydantic Models", test_pydantic_models()))
    results.append(("Configuration", test_settings()))
    results.append(("Imports", test_imports()))
    results.append(("FastAPI App", test_fastapi_app()))
    
    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(passed for _, passed in results)
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✓ ALL TESTS PASSED!")
        print("\nNEXT STEPS:")
        print("  1. Set ANTHROPIC_API_KEY in .env file")
        print("  2. Install dependencies: pip install -r requirements.txt")
        print("  3. Start the server: python app/main.py")
        print("  4. Send a compilation request to /compile endpoint")
    else:
        print("✗ SOME TESTS FAILED")
        print("Please review the output above and fix issues.")
    print("=" * 80 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
