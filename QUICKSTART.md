# Quick Start: Running the Pipeline

## Prerequisites
- Python 3.10+
- FastAPI, Uvicorn, Pydantic, Anthropic SDK installed
- `ANTHROPIC_API_KEY` environment variable set

## Installation

```bash
# Install dependencies
pip install fastapi uvicorn pydantic anthropic python-dotenv

# Create .env file
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

## Running the Pipeline

### Option 1: Direct Python Compilation

```python
from app.pipeline.manager import create_pipeline_manager

# Create manager and run compilation
manager = create_pipeline_manager()
pipeline_state = await manager.compile(
    prompt="Build an e-commerce platform with product catalog and shopping cart",
    stages=[1, 2, 3, 4, 5],
    verbose=True
)

# Check results
if pipeline_state.success:
    print(f"✓ Compilation successful: {len(pipeline_state.stage_logs)} stages")
    print(f"  Duration: {pipeline_state.total_duration_ms}ms")
    print(f"  Tokens used: {pipeline_state.total_tokens_used}")
    schemas = pipeline_state.stage3_output
else:
    print(f"✗ Compilation failed: {pipeline_state.failure_reason}")
```

### Option 2: FastAPI REST API

```bash
# Start the server
uvicorn app.main:app --reload --port 8000

# In another terminal, call the API
curl -X POST http://localhost:8000/compile \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Build a blogging platform",
    "stages": [1, 2, 3, 4, 5],
    "verbose": true
  }'
```

### Option 3: Verification Script

```bash
# Run all verification tests (no API key needed)
python verify_pipeline.py
```

## Output Interpretation

### Success Response
```json
{
  "success": true,
  "pipeline_id": "pipeline_abc123def456",
  "message": "Compilation completed successfully",
  "data": {
    "stage_logs": [
      {
        "stage_number": 1,
        "stage_name": "Intent Extraction",
        "status": "COMPLETED",
        "duration_ms": 2100
      },
      ...
    ],
    "final_schemas": {
      "ui_schema": { ... },
      "api_schema": { ... },
      "database_schema": { ... },
      "auth_rules": { ... }
    },
    "refinement_metrics": {
      "consistency_score": 0.92,
      "is_consistent": true
    }
  }
}
```

### Error with Repair
If Stage 5 detects DDL errors, the repair loop automatically attempts to fix them:
```json
{
  "success": true,
  "data": {
    "repair_attempts": 2,
    "stage_logs": [
      ...
      {
        "stage_number": 5,
        "status": "COMPLETED",
        "error_message": null
      }
    ]
  }
}
```

## Stage Descriptions

**Stage 1: Intent Extraction**
- Hashes the prompt for uniqueness
- Uses Claude 3.5 Sonnet for reasoning about intent
- Extracts entities, features, roles, and ambiguities
- Returns: IntentExtraction model

**Stage 2: System Design**
- Creates system architecture blueprint
- Designs pages, APIs, database tables
- Defines business rules and permissions
- Returns: SystemDesignBlueprint model

**Stage 3: Schema Generation**
- Generates UI schema (components, pages, flows)
- Generates REST API schema (endpoints, models)
- Generates database schema (DDL, tables, indexes)
- Generates authentication rules (roles, permissions)
- Returns: SchemaGenerationOutput model

**Stage 4: Cross-Layer Refinement**
- Validates API↔Database consistency
- Validates UI↔API compatibility
- Checks authentication consistency
- Verifies foreign key integrity
- Returns: RefinementOutput with conflicts and metrics

**Stage 5: Validation & Self-Healing**
- **Tier 1:** Pydantic structural validation
- **Tier 2:** SQLite runtime DDL verification
- **Tier 3:** Sonnet-powered repair if errors found
- Returns: Validated/repaired SchemaGenerationOutput

## Advanced Usage

### Run Specific Stages Only

```python
# Only Intent + Design
await manager.compile(prompt="...", stages=[1, 2])

# Only schemas (requires stages 1-3)
await manager.compile(prompt="...", stages=[3])
```

### Access Detailed Metrics

```python
state = await manager.compile(prompt="...")

for log in state.stage_logs:
    print(f"{log.stage_name}:")
    print(f"  Duration: {log.duration_ms}ms")
    print(f"  Tokens: {log.tokens_used}")
    print(f"  Cost: ${log.cost_usd}")

print(f"Total Cost: ${state.total_cost_estimated_usd}")
```

### Handle Errors

```python
state = await manager.compile(prompt="...")

if not state.success:
    for log in state.stage_logs:
        if log.error_message:
            print(f"Stage {log.stage_number} error: {log.error_message}")
    
    if state.repair_attempts > 0:
        print(f"Repair was attempted {state.repair_attempts} times")
```

## Monitoring & Logging

All operations produce detailed logs at INFO level:

```python
import logging
logging.basicConfig(level=logging.INFO)

# Pipeline execution will now print detailed progress
state = await manager.compile(prompt="...")
```

Log entries include:
- Stage execution progress
- DDL validation results
- Repair attempts and outcomes
- Token usage per stage
- Timing information

## Troubleshooting

### Missing API Key
```
Error: Anthropic API key not found
```
Solution: Set `ANTHROPIC_API_KEY` environment variable

### Stage Failures
Check the stage logs in the response:
```python
for log in state.stage_logs:
    if log.error_message:
        print(f"Error in {log.stage_name}: {log.error_message}")
```

### Repair Loop Exhausted
If repair attempts reach max (default: 2) without fixing:
```python
if state.repair_attempts >= 2 and not state.stage5_validation_passed:
    print("Schema could not be repaired. Manual intervention needed.")
```

### Token Limits
Monitor token usage to avoid rate limits:
```python
if state.total_tokens_used > 8000:
    print(f"Warning: High token usage ({state.total_tokens_used})")
```

## Examples

### E-commerce Platform
```bash
curl -X POST http://localhost:8000/compile \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create an e-commerce platform with product catalog, shopping cart, order management, payment processing, and admin dashboard. Support multiple payment methods.",
    "stages": [1, 2, 3, 4, 5]
  }'
```

### SaaS Application
```bash
curl -X POST http://localhost:8000/compile \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Build a project management SaaS with teams, projects, tasks, comments, file attachments, real-time notifications, and analytics.",
    "stages": [1, 2, 3, 4, 5]
  }'
```

## Performance Expectations

- **Stage 1 (Intent):** ~2-3 seconds
- **Stage 2 (Design):** ~3-5 seconds
- **Stage 3 (Schemas):** ~5-8 seconds (parallel generation)
- **Stage 4 (Refinement):** ~1-2 seconds
- **Stage 5 (Validation):** ~1-3 seconds (or longer with repairs)

**Total:** ~12-21 seconds for full pipeline

**Token Usage:** ~6,000-9,000 tokens per compilation

**Estimated Cost:** ~$0.03-$0.05 per compilation (at Anthropic pricing)

## Support & Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed system design
- [STATUS.txt](STATUS.txt) - Visual project status
- [README.md](README.md) - Project overview
