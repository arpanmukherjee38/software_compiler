"""
Stage 3: Schema Generation (Parallel Leaf Generation)

Generates the 4 core schema layers concurrently using Claude 3.5 Haiku:
- 3a: UI Schema (Components, hierarchy, routes)
- 3b: API Schema (Endpoints, request/response payloads)
- 3c: Database Schema (Tables, columns, raw DDL SQL statements)
- 3d: Auth Rules (RBAC permissions, session configs)
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any

from app.core import get_llm_client, get_settings
from app.schemas.stage2_design import SystemDesignBlueprint
from app.schemas.stage3_generation import (
    SchemaGenerationOutput,
    UISchema,
    APISchema,
    DatabaseSchema,
    AuthRules,
)

logger = logging.getLogger(__name__)


class SchemaGenerator:
    """
    Stage 3 of the compilation pipeline.
    Runs 4 concurrent code-generation sub-tasks using Claude 3.5 Haiku.
    """
    
    def __init__(self):
        self.llm_client = get_llm_client()
        self.settings = get_settings()

    async def generate_all_schemas(self, blueprint: SystemDesignBlueprint) -> SchemaGenerationOutput:
        """
        Executes 4 parallel tasks to build the full application configuration block.
        """
        logger.info(f"Starting Stage 3: Parallel Schema Generation for {blueprint.application_name}")
        
        # Trigger all 4 LLM calls concurrently via asyncio
        tasks = [
            self._generate_ui_schema(blueprint),
            self._generate_api_schema(blueprint),
            self._generate_db_schema(blueprint),
            self._generate_auth_rules(blueprint)
        ]
        
        # Wait for all leaves to resolve
        ui_res, api_res, db_res, auth_res = await asyncio.gather(*tasks)
        
        # Package directly into the unified composite schema model contract
        generation_output = SchemaGenerationOutput(
            generation_id=f"gen_{blueprint.blueprint_id}",
            ui_schema=ui_res,
            api_schema=api_res,
            database_schema=db_res,
            auth_rules=auth_res,
            generation_timestamp=datetime.utcnow().isoformat() + "Z",
            model_used=self.settings.MODEL_HAIKU
        )
        
        logger.info("Stage 3 completed: UI, API, DB, and Auth schemas successfully compiled.")
        return generation_output

    async def _generate_ui_schema(self, blueprint: SystemDesignBlueprint) -> UISchema:
        """Task 3a: Generate structural UI definitions using Haiku"""
        system_prompt = """You are an expert Frontend Architect. Generate a strict UI schema based on a System Design Blueprint.
Return ONLY valid JSON matching the 'UISchema' structure. No markdown wrappers, no trailing text."""
        
        user_msg = f"Based on this architectural design blueprint:\n{blueprint.model_dump_json()}\nGenerate a complete, structured UISchema."
        
        # Run in executor thread since the current Anthropic client call is synchronous
        loop = asyncio.get_running_loop()
        raw_res = await loop.run_in_executor(
            None, 
            lambda: self.llm_client.call_haiku_structured(system_prompt, user_msg, max_tokens=self.settings.MAX_TOKENS_STAGE3_UI)
        )
        return UISchema.model_validate(self._clean_and_parse_json(raw_res))

    async def _generate_api_schema(self, blueprint: SystemDesignBlueprint) -> APISchema:
        """Task 3b: Generate detailed API endpoints and contract shapes"""
        system_prompt = """You are an expert Backend API Engineer. Generate an API payload schema based on a System Design Blueprint.
Return ONLY valid JSON matching the 'APISchema' structure. No markdown wrappers, no trailing text."""
        
        user_msg = f"Based on this architectural design blueprint:\n{blueprint.model_dump_json()}\nGenerate a complete, structured APISchema."
        
        loop = asyncio.get_running_loop()
        raw_res = await loop.run_in_executor(
            None, 
            lambda: self.llm_client.call_haiku_structured(system_prompt, user_msg, max_tokens=self.settings.MAX_TOKENS_STAGE3_API)
        )
        return APISchema.model_validate(self._clean_and_parse_json(raw_res))

    async def _generate_db_schema(self, blueprint: SystemDesignBlueprint) -> DatabaseSchema:
        """Task 3c: Generate Relational Database Tables + CRITICAL Raw DDL Strings"""
        system_prompt = """You are a Principal Database Administrator. Generate a Database schema based on a System Design Blueprint.
CRITICAL MANDATE: You MUST populate the 'ddl_statements' field with an array of literal, runnable 'CREATE TABLE' SQL string definitions compatible with SQLite. Maintain correct dependency order so foreign keys resolve without crashing.
Return ONLY valid JSON matching the 'DatabaseSchema' structure. No markdown wrappers."""
        
        user_msg = f"Based on this architectural design blueprint:\n{blueprint.model_dump_json()}\nGenerate a complete DatabaseSchema containing raw SQL strings in 'ddl_statements'."
        
        loop = asyncio.get_running_loop()
        raw_res = await loop.run_in_executor(
            None, 
            lambda: self.llm_client.call_haiku_structured(system_prompt, user_msg, max_tokens=self.settings.MAX_TOKENS_STAGE3_DB)
        )
        return DatabaseSchema.model_validate(self._clean_and_parse_json(raw_res))

    async def _generate_auth_rules(self, blueprint: SystemDesignBlueprint) -> AuthRules:
        """Task 3d: Generate RBAC access mapping matrices"""
        system_prompt = """You are an IAM Security Specialist. Generate an application authorization profile based on a System Design Blueprint.
Return ONLY valid JSON matching the 'AuthRules' structure. No markdown wrappers, no trailing text."""
        
        user_msg = f"Based on this architectural design blueprint:\n{blueprint.model_dump_json()}\nGenerate a complete, structured AuthRules configuration."
        
        loop = asyncio.get_running_loop()
        raw_res = await loop.run_in_executor(
            None, 
            lambda: self.llm_client.call_haiku_structured(system_prompt, user_msg, max_tokens=self.settings.MAX_TOKENS_STAGE3_AUTH)
        )
        return AuthRules.model_validate(self._clean_and_parse_json(raw_res))

    def _clean_and_parse_json(self, raw_str: str) -> Dict[str, Any]:
        """Ensures markdown formatting blocks are stripped before passing to JSON parser."""
        cleaned = raw_str.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        return json.loads(cleaned.strip())


def create_schema_generator() -> SchemaGenerator:
    """Factory utility matching current pipeline module patterns."""
    return SchemaGenerator()