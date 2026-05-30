import sqlite3
import boto3
import json
from typing import Dict, Any

class Stage5Healer:
    def __init__(self):
        # Initializing AWS Bedrock client for Claude 3.5 Sonnet
        self.bedrock_client = boto3.client(service_name="bedrock-runtime", region_name="us-east-1")
        self.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"

    def execute_in_memory_proof(self, ddl_script: str) -> Dict[str, Any]:
        """Attempts to execute DDL in an isolated in-memory SQLite database."""
        print("\n[INFO] Stage 5: Initializing Isolated In-Memory SQLite Workspace...")
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        
        try:
            # Executing the generated SQL statements
            cursor.executescript(ddl_script)
            conn.commit()
            print("[SUCCESS] Stage 5: Runtime Schema Verification Passed (100% Valid).")
            return {"status": "success", "verified_ddl": ddl_script}
            
        except sqlite3.OperationalError as e:
            error_message = str(e)
            print(f"[ERROR] Stage 5: Native Execution Exception Intercepted!")
            print(f"👉 Traceback: {error_message}")
            
            # Triggering the Self-Healing Loop automatically
            return self.trigger_self_healing_loop(ddl_script, error_message)
        finally:
            conn.close()

    def trigger_self_healing_loop(self, broken_ddl: str, error_trace: str) -> Dict[str, Any]:
        print("[HEALER] Initializing Self-Healing Loop... Routing payload to Claude 3.5 Sonnet.")
        
        healing_prompt = f"""
        You are the Stage 5 Self-Healing Engine of a Software Compiler.
        The following DDL script failed to execute in an empty SQLite database.
        
        [NATIVE ERROR INTERCEPTED]:
        {error_trace}
        
        [BROKEN DDL SCRIPT]:
        {broken_ddl}
        
        Analyze the dependency order or syntax error. Fix the constraints (e.g., reorder table creation rows so foreign keys reference existing tables). Return ONLY valid SQL. No markdown wrappers, no explanations.
        """

        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 2000,
            "messages": [{"role": "user", "content": healing_prompt}]
        })

        try:
            response = self.bedrock_client.invoke_model(body=body, modelId=self.model_id)
            response_body = json.loads(response.get("body").read())
            patched_ddl = response_body["content"][0]["text"].strip()
            
            print("[HEALER] Patch received from Claude 3.5 Sonnet. Re-executing verification proof...")
            
            # Re-testing the fixed script inside a clean in-memory workspace
            conn = sqlite3.connect(":memory:")
            cursor = conn.cursor()
            cursor.executescript(patched_ddl)
            conn.commit()
            conn.close()
            
            print("[SUCCESS] Stage 5: Self-Healing Resolved Script. Distribution Complete.")
            return {"status": "healed", "verified_ddl": patched_ddl}
            
        except Exception as healing_failed_exception:
            print(f"[CRITICAL] Stage 5 Self-Healing loop failed: {str(healing_failed_exception)}")
            return {"status": "failed", "error": error_trace}