"""
Stage 5 Part 3: Self-Healing Repair Loop

Surgically fixes broken schemas when DDL execution fails.
Uses Claude 3.5 Sonnet to intelligently repair SQL syntax errors.
"""

import logging
from typing import Optional, Tuple, List
import json

from app.core import get_llm_client, get_settings
from app.engine.runtime_proof import RuntimeProof
from app.schemas.stage3_generation import DatabaseSchema, TableDefinition, ColumnDefinition

logger = logging.getLogger(__name__)


class RepairEngine:
    """
    Self-healing repair loop for broken database schemas.
    
    When SQLite runtime verification fails, this engine:
    1. Analyzes the error message
    2. Identifies the broken schema block
    3. Sends to Claude 3.5 Sonnet for intelligent repair
    4. Re-verifies with RuntimeProof
    5. Tracks repair attempts (max 2 per block)
    """
    
    def __init__(self):
        self.llm_client = get_llm_client()
        self.settings = get_settings()
        self.runtime_proof = RuntimeProof()
        self.repair_history: List[dict] = []
    
    def repair_schema(
        self,
        database_schema: DatabaseSchema,
        error_message: str,
        failed_statement: Optional[str] = None,
        max_retries: int = 2
    ) -> Tuple[bool, Optional[DatabaseSchema], List[dict]]:
        """
        Attempt to repair a broken database schema.
        
        Args:
            database_schema: The broken DatabaseSchema
            error_message: Error from SQLite execution
            failed_statement: The specific SQL statement that failed
            max_retries: Maximum repair attempts (default: 2)
            
        Returns:
            Tuple of (success: bool, repaired_schema: Optional[DatabaseSchema], repairs_made: List[dict])
        """
        logger.info(f"Starting repair loop for broken schema (max {max_retries} attempts)")
        logger.debug(f"Error: {error_message}")
        
        current_schema = database_schema
        repairs_made = []
        
        for attempt in range(1, max_retries + 1):
            logger.info(f"Repair attempt {attempt}/{max_retries}")
            
            try:
                # Call Sonnet for repair
                repaired_ddl = self._call_repair_loop(
                    current_schema=current_schema,
                    error_message=error_message,
                    failed_statement=failed_statement,
                    attempt_number=attempt
                )
                
                # Parse the repaired DDL back into schema
                repaired_schema = self._parse_repaired_ddl(repaired_ddl, database_schema)
                
                # Verify the repair
                success, error, _ = self.runtime_proof.verify_ddl(repaired_schema.ddl_statements)
                
                repair_record = {
                    "attempt": attempt,
                    "previous_error": error_message,
                    "repair_successful": success,
                    "new_error": error if not success else None
                }
                repairs_made.append(repair_record)
                self.repair_history.append(repair_record)
                
                if success:
                    logger.info(f"✓ Schema repaired successfully on attempt {attempt}")
                    return True, repaired_schema, repairs_made
                else:
                    logger.warning(f"Repair attempt {attempt} failed: {error}")
                    error_message = error  # Update for next attempt
                    current_schema = repaired_schema  # Use partially repaired schema for next try
            
            except Exception as e:
                logger.error(f"Exception during repair attempt {attempt}: {str(e)}", exc_info=True)
                repair_record = {
                    "attempt": attempt,
                    "previous_error": error_message,
                    "repair_successful": False,
                    "exception": str(e)
                }
                repairs_made.append(repair_record)
                self.repair_history.append(repair_record)
        
        logger.error(f"All {max_retries} repair attempts exhausted")
        return False, None, repairs_made
    
    def _call_repair_loop(
        self,
        current_schema: DatabaseSchema,
        error_message: str,
        failed_statement: Optional[str],
        attempt_number: int
    ) -> str:
        """
        Call Claude 3.5 Sonnet to repair the broken schema.
        
        Args:
            current_schema: Current database schema
            error_message: SQLite error message
            failed_statement: The SQL statement that failed
            attempt_number: Which repair attempt this is
            
        Returns:
            Repaired DDL statements as string
        """
        logger.info(f"Calling Sonnet repair loop (attempt {attempt_number})")
        
        # Build the repair prompt
        system_prompt = """You are an expert SQL database schema repair specialist.
Your task is to analyze the broken SQL schema and error message, then provide a corrected version.

IMPORTANT RULES:
1. Return ONLY the corrected SQL statements (no explanation, no markdown)
2. Each statement must be on a single line or complete
3. Ensure all foreign keys reference existing tables
4. Fix syntax errors completely
5. Preserve the original table structure as much as possible

If there are circular foreign key dependencies, remove the problematic ones.
If column types are wrong, fix them to standard SQL types."""
        
        # Build the user message
        repair_context = f"""
BROKEN SCHEMA:
{chr(10).join(current_schema.ddl_statements)}

ERROR MESSAGE:
{error_message}

{f'FAILED STATEMENT: {failed_statement}' if failed_statement else ''}

REPAIR ATTEMPT: {attempt_number}

Please provide the corrected DDL statements that will execute without errors."""
        
        # Call Sonnet
        try:
            response = self.llm_client.call_sonnet_reasoning(
                system_prompt=system_prompt,
                user_message=repair_context,
                temperature=self.settings.REPAIR_TEMPERATURE,
                max_tokens=3000
            )
            
            logger.debug("Sonnet repair response received")
            return response
        
        except Exception as e:
            logger.error(f"Error calling Sonnet repair loop: {str(e)}")
            raise
    
    def _parse_repaired_ddl(
        self,
        repaired_ddl: str,
        original_schema: DatabaseSchema
    ) -> DatabaseSchema:
        """
        Parse repaired DDL string back into a DatabaseSchema object.
        
        This is a simplified parser. In production, would use a proper SQL parser.
        
        Args:
            repaired_ddl: Repaired DDL statements as string
            original_schema: Original schema for reference
            
        Returns:
            DatabaseSchema with updated ddl_statements
        """
        logger.info("Parsing repaired DDL")
        
        # Split into individual statements
        statements = [s.strip() for s in repaired_ddl.split(';') if s.strip()]
        
        # Update the schema's DDL statements
        repaired_schema = DatabaseSchema(
            database_type=original_schema.database_type,
            tables=original_schema.tables,  # Keep table definitions for now
            ddl_statements=statements,
            views=original_schema.views,
            seed_data=original_schema.seed_data,
            indexes=original_schema.indexes,
            constraints=original_schema.constraints,
            generation_id=original_schema.generation_id
        )
        
        logger.info(f"Parsed {len(statements)} DDL statements from repair response")
        return repaired_schema
    
    def get_repair_history(self) -> List[dict]:
        """Get the history of all repair attempts."""
        return self.repair_history
    
    def clear_repair_history(self) -> None:
        """Clear the repair history."""
        self.repair_history = []


class ValidationResult:
    """Result of validation and repair process."""
    
    def __init__(
        self,
        success: bool,
        database_schema: Optional[DatabaseSchema] = None,
        error_message: Optional[str] = None,
        repair_attempts: int = 0,
        repair_history: Optional[List[dict]] = None,
        pydantic_errors: Optional[List[str]] = None,
        runtime_proof_passed: bool = False
    ):
        self.success = success
        self.database_schema = database_schema
        self.error_message = error_message
        self.repair_attempts = repair_attempts
        self.repair_history = repair_history or []
        self.pydantic_errors = pydantic_errors or []
        self.runtime_proof_passed = runtime_proof_passed
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "success": self.success,
            "error_message": self.error_message,
            "repair_attempts": self.repair_attempts,
            "repair_history": self.repair_history,
            "pydantic_errors": self.pydantic_errors,
            "runtime_proof_passed": self.runtime_proof_passed
        }


def create_repair_engine() -> RepairEngine:
    """Factory function to create a RepairEngine instance."""
    return RepairEngine()
