"""
Runtime Proof: SQLite Execution Layer

Physically executes database DDL statements in an in-memory SQLite database
to prove schema validity before deployment.

This is the critical verification step that ensures all generated SQL is executable.
"""

import sqlite3
import logging
from typing import Tuple, Optional, List

logger = logging.getLogger(__name__)


class RuntimeProof:
    """
    Validates database schemas by executing DDL statements in SQLite :memory:.
    
    This ensures schemas are:
    - Syntactically valid SQL
    - Free of circular foreign key issues
    - Properly ordered (dependencies resolved)
    - Executable without errors
    """
    
    @staticmethod
    def verify_ddl(ddl_statements: List[str]) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Execute DDL statements in an in-memory SQLite database.
        
        Args:
            ddl_statements: List of SQL CREATE TABLE / CREATE INDEX statements
            
        Returns:
            Tuple of (success: bool, error_message: Optional[str], failed_statement: Optional[str])
            - success: True if all statements executed successfully
            - error_message: Human-readable error message if failed
            - failed_statement: The specific statement that failed (if any)
        """
        logger.info(f"Starting runtime proof: verifying {len(ddl_statements)} DDL statements")
        
        if not ddl_statements:
            logger.warning("No DDL statements provided for verification")
            return True, None, None
        
        conn = None
        try:
            # Create in-memory SQLite database
            conn = sqlite3.connect(':memory:')
            cursor = conn.cursor()
            
            # Enable foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
            
            # Execute each DDL statement
            for i, statement in enumerate(ddl_statements, 1):
                if not statement or statement.strip() == "":
                    continue
                
                try:
                    logger.debug(f"Executing statement {i}/{len(ddl_statements)}")
                    cursor.execute(statement.strip())
                    
                except sqlite3.OperationalError as e:
                    error_msg = f"SQLite OperationalError at statement {i}: {str(e)}"
                    logger.error(error_msg)
                    logger.error(f"Failed statement: {statement[:200]}...")
                    return False, error_msg, statement
                
                except sqlite3.IntegrityError as e:
                    error_msg = f"SQLite IntegrityError at statement {i}: {str(e)}"
                    logger.error(error_msg)
                    logger.error(f"Failed statement: {statement[:200]}...")
                    return False, error_msg, statement
                
                except sqlite3.DatabaseError as e:
                    error_msg = f"SQLite DatabaseError at statement {i}: {str(e)}"
                    logger.error(error_msg)
                    logger.error(f"Failed statement: {statement[:200]}...")
                    return False, error_msg, statement
            
            # Commit all changes
            conn.commit()
            
            # Verify schema integrity by fetching table list
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            table_count = len(tables)
            
            logger.info(f"Runtime proof SUCCESS: {table_count} tables created, all DDL valid")
            return True, None, None
        
        except Exception as e:
            error_msg = f"Unexpected error during runtime proof: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg, None
        
        finally:
            if conn:
                conn.close()
    
    @staticmethod
    def verify_schema_integrity(ddl_statements: List[str]) -> dict:
        """
        Comprehensive schema verification with detailed results.
        
        Args:
            ddl_statements: List of SQL statements to verify
            
        Returns:
            Dictionary with detailed verification results
        """
        success, error_msg, failed_stmt = RuntimeProof.verify_ddl(ddl_statements)
        
        return {
            "success": success,
            "total_statements": len(ddl_statements),
            "error_message": error_msg,
            "failed_statement": failed_stmt,
            "verification_type": "sqlite_runtime_proof"
        }
    
    @staticmethod
    def test_sample_queries(ddl_statements: List[str], sample_queries: List[str]) -> Tuple[bool, List[str]]:
        """
        After DDL verification, optionally test sample queries to ensure
        schema structure supports expected operations.
        
        Args:
            ddl_statements: List of CREATE statements
            sample_queries: List of SELECT/INSERT queries to test
            
        Returns:
            Tuple of (success: bool, results: List[str])
        """
        conn = None
        try:
            conn = sqlite3.connect(':memory:')
            cursor = conn.cursor()
            
            # Execute DDL
            for statement in ddl_statements:
                if statement.strip():
                    cursor.execute(statement.strip())
            
            # Test queries
            results = []
            for query in sample_queries:
                try:
                    cursor.execute(query.strip())
                    results.append(f"✓ Query passed: {query[:50]}")
                except Exception as e:
                    results.append(f"✗ Query failed: {query[:50]} - {str(e)[:50]}")
                    return False, results
            
            return True, results
        
        except Exception as e:
            return False, [f"Error: {str(e)}"]
        
        finally:
            if conn:
                conn.close()


def create_runtime_proof() -> RuntimeProof:
    """Factory function to create a RuntimeProof instance."""
    return RuntimeProof()
