# Software Generation Compiler - Architecture & Implementation Summary

## ✓ COMPLETED - Step 1: Pydantic Data Models (Data Contracts)

We have built a complete, strict type-safe data model architecture for the entire 5-stage pipeline. These models serve as immutable contracts between stages.

### Stage 1: Intent Extraction Output

**File:** `app/schemas/stage1_intent.py`

```python
IntentExtraction  # Main output contract
├── IntentExtraction
│   ├── prompt_hash: str
│   ├── application_name: str
│   ├── application_description: str
│   ├── core_entities: List[Entity]
│   │   └── Entity
│   │       ├── name: str
│   │       ├── description: str
│   │       ├── properties: List[str]
│   │       └── relationships: Dict[str, str]
│   ├── features: List[Feature]
│   │   └── Feature
│   │       ├── name: str
│   │       ├── type: FeatureType (enum)
│   │       ├── description: str
│   │       ├── priority: int (1-10)
│   │       ├── dependencies: List[str]
│   │       └── tags: List[str]
│   ├── requirements: List[Requirement]
│   │   └── Requirement
│   │       ├── id: str
│   │       ├── text: str
│   │       ├── type: str
│   │       ├── resolved: bool
│   │       └── clarification_needed: bool
│   ├── identified_roles: List[str]
│   ├── external_integrations: List[str]
│   ├── ambiguities: List[Ambiguity]
│   │   └── Ambiguity
│   │       ├── description: str
│   │       ├── affected_components: List[str]
│   │       ├── suggested_assumption: str
│   │       └── confidence: float (0-1)
│   ├── assumptions_logged: List[str]
│   ├── extraction_confidence: float (0-1)
│   ├── is_complete: bool
│   └── missing_information: List[str]
```

**Key Features:**

- Enum types for strict feature categorization
- Ambiguity tracking with suggested assumptions
- Confidence scoring
- Complete traceability (prompt_hash)

---

### Stage 2: System Design Blueprint Output

**File:** `app/schemas/stage2_design.py`

```python
SystemDesignBlueprint  # Main output contract
├── blueprint_id: str
├── application_name: str
├── pages: List[PageDefinition]
│   └── PageDefinition
│       ├── id: str
│       ├── name: str
│       ├── page_type: PageType (enum: dashboard, list, detail, form, modal, etc.)
│       ├── description: str
│       ├── required_roles: List[str]
│       ├── related_api_endpoints: List[str]
│       ├── core_entities: List[str]
│       ├── features: List[str]
│       └── child_pages: List[str]
├── api_groups: List[APIEndpointGroup]
│   └── APIEndpointGroup
│       ├── id: str
│       ├── name: str
│       ├── resource_name: str
│       ├── endpoints: List[APIEndpoint]
│       │   └── APIEndpoint
│       │       ├── id: str
│       │       ├── path: str
│       │       ├── method: HTTPMethod (enum: GET, POST, PUT, PATCH, DELETE)
│       │       ├── description: str
│       │       ├── required_roles: List[str]
│       │       ├── request_entity: str
│       │       └── response_entity: str
│       └── base_path: str
├── core_tables: List[DatabaseTable]
│   └── DatabaseTable
│       ├── name: str
│       ├── description: str
│       ├── columns: List[str]
│       ├── primary_key: str
│       ├── foreign_keys: Dict[str, str]
│       ├── indexes: List[str]
│       └── unique_constraints: List[str]
├── business_rules: List[BusinessRule]
│   └── BusinessRule
│       ├── id: str
│       ├── description: str
│       ├── affected_entities: List[str]
│       ├── validation_logic: str
│       └── error_message: str
├── roles: List[RolePermissionMatrix]
│   └── RolePermissionMatrix
│       ├── role_name: str
│       ├── description: str
│       ├── permissions: Dict[str, List[str]]
│       ├── page_access: List[str]
│       └── api_access: List[str]
├── is_multi_tenant: bool
├── is_real_time: bool
├── requires_payments: bool
├── requires_notifications: bool
├── external_integrations: List[str]
├── security_considerations: List[str]
├── data_privacy_notes: List[str]
├── design_rationale: Dict[str, str]
└── is_validated: bool
```

**Key Features:**

- Complete UI architecture mapping
- RESTful API structure with explicit RBAC
- Database schema blueprint with foreign keys and indexes
- Business rule encapsulation
- Multi-tenant and real-time capability flags

---

### Stage 3: Schema Generation Output

**File:** `app/schemas/stage3_generation.py`

Four parallel schemas combined into one output:

```python
SchemaGenerationOutput
├── 3a: UISchema
│   ├── components: List[UIComponent]
│   │   └── UIComponent
│   │       ├── id: str
│   │       ├── type: ComponentType (button, input, select, table, form, etc.)
│   │       ├── label: str
│   │       ├── field_type: FieldType (string, integer, date, email, enum, etc.)
│   │       ├── validation_rules: List[str]
│   │       ├── required: bool
│   │       ├── default_value: Any
│   │       └── options: List[Dict]
│   └── routes: List[RouteDefinition]
│       └── RouteDefinition
│           ├── path: str
│           ├── page_id: str
│           └── required_roles: List[str]
│
├── 3b: APISchema
│   ├── base_url: str
│   ├── version: str
│   ├── endpoints: List[APIEndpointSchema]
│   │   └── APIEndpointSchema
│   │       ├── id: str
│   │       ├── path: str
│   │       ├── method: str
│   │       ├── request: RequestPayload
│   │       │   ├── content_type: str
│   │       │   ├── required_fields: List[str]
│   │       │   └── fields: Dict[str, FieldType]
│   │       ├── response: ResponsePayload
│   │       │   ├── status_code: int
│   │       │   └── fields: Dict[str, FieldType]
│   │       └── error_responses: List[Dict]
│   ├── authentication_schemes: Dict[str, Dict]
│   └── error_codes: Dict[int, str]
│
├── 3c: DatabaseSchema
│   ├── database_type: str (postgresql, sqlite, mysql)
│   ├── tables: List[TableDefinition]
│   │   └── TableDefinition
│   │       ├── name: str
│   │       ├── columns: List[ColumnDefinition]
│   │       │   └── ColumnDefinition
│   │       │       ├── name: str
│   │       │       ├── data_type: str
│   │       │       ├── nullable: bool
│   │       │       ├── primary_key: bool
│   │       │       ├── foreign_key: str
│   │       │       ├── unique: bool
│   │       │       └── indexed: bool
│   │       ├── primary_key: str
│   │       ├── foreign_keys: Dict[str, str]
│   │       └── constraints: List[str]
│   ├── ddl_statements: List[str]  # Raw CREATE TABLE statements
│   ├── views: List[str]
│   └── seed_data: Dict[str, List[Dict]]
│
└── 3d: AuthRules
    ├── roles: List[Dict]
    ├── permissions: List[PermissionDefinition]
    │   └── PermissionDefinition
    │       ├── resource: str
    │       ├── action: str
    │       ├── description: str
    │       └── roles: List[str]
    ├── tokens: List[TokenDefinition]
    │   └── TokenDefinition
    │       ├── name: str
    │       ├── ttl_seconds: int
    │       └── scope: List[str]
    ├── default_role: str
    ├── super_admin_role: str
    └── session_config: Dict
```

**Key Features:**

- Complete UI component library with validation rules
- Explicit API request/response structure with type information
- **RAW DDL STATEMENTS** for SQLite execution verification
- Token-based auth configuration
- Seed data support

---

### Stage 4: Refinement Output

**File:** `app/schemas/stage4_refinement.py`

```python
RefinementOutput
├── refinement_id: str
├── consistency_checks: List[ConsistencyCheck]
│   └── ConsistencyCheck
│       ├── check_id: str
│       ├── check_name: str (e.g., "API_to_Database_Mapping")
│       ├── source_layer: str
│       ├── target_layer: str
│       ├── passed: bool
│       ├── coverage_percentage: float (0-100)
│       └── conflicts_found: List[CrossLayerConflict]
│           └── CrossLayerConflict
│               ├── conflict_id: str
│               ├── type: ConflictType (enum)
│               ├── severity: ConflictSeverity (critical, high, medium, low)
│               ├── description: str
│               ├── affected_layers: List[str]
│               ├── root_cause: str
│               ├── suggested_fix: str
│               ├── auto_resolvable: bool
│               └── requires_user_input: bool
├── metrics: RefinementMetrics
│   ├── total_checks: int
│   ├── checks_passed: int
│   ├── total_conflicts: int
│   ├── critical_conflicts: int
│   ├── overall_consistency_score: float (0-100%)
│   └── is_consistent: bool
├── conflicts: List[CrossLayerConflict]
├── layer_compatibility_matrix: Dict[str, Dict[str, bool]]
└── recommendations: List[str]
```

**Key Features:**

- Comprehensive consistency checking between all layers
- Severity-based conflict classification
- Auto-resolvable vs. user-input-required distinction
- Overall consistency score and metrics

---

### Stage 5: Pipeline State & Validation

**File:** `app/schemas/pipeline_state.py`

```python
PipelineState
├── pipeline_id: str
├── execution_status: ExecutionStatus (enum: not_started, in_progress, completed, failed)
├── original_prompt: str
├── prompt_hash: str
├── stage_logs: List[StageExecutionLog]
│   └── StageExecutionLog
│       ├── stage_number: int
│       ├── stage_name: str
│       ├── status: StageStatus (enum)
│       ├── start_time: str
│       ├── end_time: str
│       ├── duration_ms: float
│       ├── retries_triggered: int
│       ├── errors: List[str]
│       ├── warnings: List[str]
│       ├── model_used: str
│       ├── tokens_used: int
│       └── details: Dict[str, Any]
├── stage1_output: IntentExtraction
├── stage2_output: SystemDesignBlueprint
├── stage3_output: SchemaGenerationOutput
├── stage4_output: RefinementOutput
├── stage5_output: ValidationResult  # (TBD)
├── total_duration_ms: float
├── total_tokens_used: int
├── total_cost_estimated_usd: float
├── repair_loop_triggered: bool
├── repair_attempts: int
├── repair_history: List[Dict]
├── success: bool
├── failure_reason: str
└── metadata: Dict[str, Any]
```

**Key Features:**

- Complete execution audit trail
- Token and cost tracking across all stages
- Repair loop history
- Comprehensive error and warning logging

---

## ✓ COMPLETED - Step 2: Stage 1 & Stage 2 Implementation

### Stage 1: Intent Extractor

**File:** `app/pipeline/stage1_extractor.py`

**Workflow:**

1. **Hash the prompt** for tracking
2. **Reasoning Phase (Sonnet):** Deep analysis of requirements
3. **Extraction Phase (Haiku):** Structured JSON extraction
4. **Build & Validate:** Create `IntentExtraction` object with full validation

**Key Methods:**

- `extract_intent(raw_prompt)` → `IntentExtraction`
- `_reason_about_intent()` → Detailed reasoning string
- `_extract_structured_intent()` → JSON extraction
- `_build_intent_object()` → Pydantic validation and object building

**Model Usage:**

- Claude 3.5 Sonnet: Reasoning (temperature 0.7, ~2000 tokens)
- Claude 3.5 Haiku: JSON extraction (temperature 0.2, ~2000 tokens)

---

### Stage 2: System Designer

**File:** `app/pipeline/stage2_designer.py`

**Workflow:**

1. **Architecture Reasoning (Sonnet):** Understand the full system design
2. **Design Extraction (Haiku):** Generate pages, APIs, tables, rules
3. **Build & Validate:** Create `SystemDesignBlueprint` object

**Key Methods:**

- `design_system(intent)` → `SystemDesignBlueprint`
- `_reason_about_architecture()` → Architectural reasoning
- `_extract_design_structure()` → JSON design extraction
- `_build_blueprint_object()` → Pydantic validation and object building

**Model Usage:**

- Claude 3.5 Sonnet: Architecture reasoning (temperature 0.7, ~3000 tokens)
- Claude 3.5 Haiku: Design extraction (temperature 0.2, ~3000 tokens)

**Design Elements Generated:**

- UI Pages (dashboard, list, detail, form, modal, admin, login)
- API Endpoint Groups (RESTful structure with RBAC)
- Database Tables (with primary/foreign keys, indexes)
- Business Rules (validation logic)
- Role Permission Matrices (complete RBAC)

---

## ✓ COMPLETED - Core Infrastructure

### Configuration (`app/core/config.py`)

- Environment variable loading
- Model configuration (Sonnet/Haiku)
- Token limits per stage
- Temperature settings (reasoning vs. structured)
- API key validation

### LLM Client (`app/core/llm.py`)

- Anthropic SDK wrapper
- `call_sonnet_reasoning()` for creative/analytical tasks
- `call_haiku_structured()` for deterministic JSON generation
- `call_repair_loop()` for error recovery
- Token usage tracking
- Multi-turn conversation support (prepared for future use)

### FastAPI Application (`app/main.py`)

- Health check endpoint
- `/compile` endpoint (full pipeline)
- `/compile/stage1` endpoint (intent extraction only)
- `/compile/stage1_stage2` endpoint (stages 1-2 only)
- Error handling and logging

---

## 📋 REMAINING WORK - Stages 3, 4, and 5

### Stage 3: Schema Generation (Parallel Generation)

**File:** `app/pipeline/stage3_generator.py` (TO BUILD)

**Task 3a: UI Schema Generator**

- Input: SystemDesignBlueprint
- Output: UISchema with all components and routes
- Model: Claude 3.5 Haiku (deterministic)

**Task 3b: API Schema Generator**

- Input: SystemDesignBlueprint
- Output: APISchema with endpoints, payloads, auth
- Model: Claude 3.5 Haiku (deterministic)

**Task 3c: Database Schema Generator**

- Input: SystemDesignBlueprint
- Output: DatabaseSchema with DDL statements
- Model: Claude 3.5 Haiku (deterministic)
- **Critical:** Generate raw SQL CREATE TABLE statements for runtime verification

**Task 3d: Auth Rules Generator**

- Input: SystemDesignBlueprint
- Output: AuthRules with roles, permissions, tokens
- Model: Claude 3.5 Haiku (deterministic)

**Implementation Pattern:**

```python
class SchemaGenerator:
    def generate_schemas(blueprint) -> SchemaGenerationOutput:
        ui_schema = await generate_ui_schema(blueprint)
        api_schema = await generate_api_schema(blueprint)
        db_schema = await generate_db_schema(blueprint)
        auth_rules = await generate_auth_rules(blueprint)
        return SchemaGenerationOutput(
            ui_schema=ui_schema,
            api_schema=api_schema,
            database_schema=db_schema,
            auth_rules=auth_rules
        )
```

---

### Stage 4: Refinement Layer (Cross-Layer Consistency)

**File:** `app/pipeline/stage4_refiner.py` (TO BUILD)

**Consistency Checks to Implement:**

1. **API ↔ Database Mapping**
   - Every API request field exists as a DB column
   - Every API response field can be retrieved from DB
   - Foreign key relationships are valid

2. **UI ↔ API Mapping**
   - Every form input maps to an API endpoint
   - Every table column matches API response fields
   - Required UI elements have corresponding API endpoints

3. **UI ↔ Database Mapping**
   - UI components reference valid entities
   - Form validation aligns with DB constraints

4. **Auth ↔ Pages Mapping**
   - Roles defined in AuthRules match page requirements
   - All page role requirements are satisfiable

5. **Auth ↔ API Mapping**
   - API endpoint auth requirements match role definitions
   - No orphaned permissions

6. **Business Rules ↔ All Layers**
   - All affected entities exist
   - Validation logic can be enforced at appropriate layer

**Output:**

- Comprehensive `RefinementOutput` with conflict list
- Severity scoring (critical → info)
- Auto-resolvable recommendations
- Consistency percentage score

**Implementation Pattern:**

```python
class CrossLayerRefiner:
    def refine(schemas: SchemaGenerationOutput) -> RefinementOutput:
        checks = [
            check_api_to_database(schemas),
            check_ui_to_api(schemas),
            check_ui_to_database(schemas),
            check_auth_consistency(schemas),
            check_business_rules(schemas),
        ]
        conflicts = [c for check in checks for c in check.conflicts]
        return RefinementOutput(
            consistency_checks=checks,
            conflicts=conflicts,
            metrics=calculate_metrics(conflicts)
        )
```

---

### Stage 5: Validation & Self-Healing Repair Loop

**File:** `app/engine/validator.py`, `app/engine/runtime_proof.py`, `app/engine/repair.py` (TO BUILD)

**Tier 1: Pydantic Validation**

- Deep validation of all schema objects
- Type checking, required fields, enum validation
- Catch structural errors

**Tier 2: Runtime Proof (THE CRITICAL PIECE)**

```python
class RuntimeProof:
    def verify_db_schema(db_schema: DatabaseSchema) -> bool:
        """
        Execute generated DDL statements in SQLite :memory: database.

        1. Create in-memory SQLite database
        2. Execute each DDL statement
        3. Validate schema integrity
        4. Check foreign key constraints
        5. Return success/failure with detailed error
        """
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()

        for ddl_statement in db_schema.ddl_statements:
            try:
                cursor.execute(ddl_statement)
            except sqlite3.OperationalError as e:
                return False, str(e), ddl_statement

        conn.commit()
        return True, "Schema valid", None
```

**Tier 3: Self-Healing Repair Loop**

```python
class RepairEngine:
    def repair(broken_schema, error_message) -> fixed_schema:
        """
        Surgical error fixing:
        1. Parse error message
        2. Identify affected schema block
        3. Send to Sonnet with repair prompt
        4. Re-verify with RuntimeProof
        5. Max 2 retries per block
        """
        for attempt in range(2):  # MAX_REPAIR_ATTEMPTS
            repaired = self.llm.call_repair_loop(
                schema=broken_schema,
                error=error_message
            )

            success, error, _ = verify_db_schema(repaired)
            if success:
                return repaired

            error_message = error  # Update for next attempt

        raise ValidationError(f"Could not fix: {error_message}")
```

**Complete Workflow:**

```python
def validate_and_repair(schemas: SchemaGenerationOutput) -> ValidationResult:
    try:
        # Tier 1: Pydantic validation
        schemas.validate()

        # Tier 2: Runtime proof
        success, error, broken_ddl = runtime_proof(schemas.database_schema)

        if not success:
            # Tier 3: Self-healing repair
            print(f"Error detected: {error}")
            print(f"Triggering repair loop...")

            repaired_schema = repair_engine.repair(
                broken_schema=schemas.database_schema,
                error_message=error
            )

            schemas.database_schema = repaired_schema

            # Re-verify
            success, error, _ = runtime_proof(repaired_schema)
            if not success:
                raise ValidationError(f"Repair failed: {error}")

        return ValidationResult(success=True, schemas=schemas)

    except Exception as e:
        return ValidationResult(success=False, error=str(e))
```

---

### Pipeline Manager (`app/pipeline/manager.py`)

**File:** TO BUILD

Orchestrates the full 5-stage pipeline:

```python
class PipelineManager:
    async def compile(prompt: str) -> PipelineState:
        """Orchestrate all 5 stages."""
        state = PipelineState(original_prompt=prompt)

        state.stage1_output = stage1_extractor.extract_intent(prompt)
        state.stage2_output = stage2_designer.design_system(state.stage1_output)
        state.stage3_output = stage3_generator.generate_schemas(state.stage2_output)
        state.stage4_output = stage4_refiner.refine(state.stage3_output)
        state.stage5_output = stage5_validator.validate_and_repair(state.stage3_output)

        state.success = state.stage5_output.success
        state.total_cost_estimated_usd = estimate_cost(state)

        return state
```

---

## 📊 Evaluation Framework (TO BUILD)

### Dataset: 20 Test Vectors

**File:** `app/evaluation/dataset.py`

**10 Standard Prompts:**

1. E-commerce Platform
2. Content Management System
3. Project Management Tool
4. Social Network
5. CRM System
6. Learning Management System
7. Healthcare Portal
8. Financial Dashboard
9. Travel Booking System
10. Restaurant Reservation System

**10 Pressure/Edge Cases:**

1. Maximally vague prompt
2. Conflicting requirements
3. Overloaded with integrations
4. Ambiguous role definitions
5. Circular dependencies in features
6. Minimal information provided
7. Contradictory permission requirements
8. Extreme entity count
9. Missing core information
10. Intentionally malformed requirements

### Metrics Runner

**File:** `app/evaluation/runner.py`

**Tracked Metrics per Run:**

- Success (True/False)
- Retries Triggered (count per stage)
- Root Failure Types (parsing, validation, runtime)
- Latency per stage (ms)
- Total latency (ms)
- Token usage per stage
- Estimated cost (USD)
- Consistency score
- Number of conflicts detected

---

## 🎯 Next Immediate Steps

1. **Stage 3 Generator**
   - Implement parallel schema generation (3a-3d)
   - Create Haiku prompts for each schema type
   - Build the 4 separate generator functions
   - Combine into `SchemaGenerationOutput`

2. **Stage 4 Refiner**
   - Implement consistency checks (6 check types)
   - Build conflict detection logic
   - Create metrics calculation
   - Integrate with Sonnet for complex analysis

3. **Stage 5 Validation & Repair**
   - Build validator with 3 tiers
   - Implement SQLite runtime proof
   - Create surgical repair loop
   - Add retry logic and tracking

4. **Pipeline Manager**
   - Orchestrate all 5 stages
   - Manage state passing
   - Track metrics and costs
   - Handle error scenarios

5. **Evaluation Framework**
   - Create 20 test vectors
   - Build metrics runner
   - Add reporting and analysis

---

## 💻 Running the System Now

### Step 1: Set up environment

```bash
cd c:\Users\mukhe\software-compiler
cp .env.example .env
# Edit .env and add ANTHROPIC_API_KEY
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run validation tests

```bash
python test_setup.py
```

### Step 4: Start the server

```bash
python app/main.py
```

### Step 5: Test the API

```bash
curl -X POST http://localhost:8000/compile \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments."
  }'
```

---

## 📈 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER PRODUCT PROMPT                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼─────────┐
                    │  STAGE 1          │
                    │ Intent Extraction │
                    │  (Sonnet/Haiku)   │
                    └────────┬──────────┘
                             │
                     IntentExtraction
                             │
                    ┌────────▼────────────┐
                    │  STAGE 2             │
                    │ System Design        │
                    │ (Sonnet/Haiku)       │
                    └────────┬─────────────┘
                             │
                   SystemDesignBlueprint
                             │
           ┌─────────────────┼──────────────────┐
           │                 │                  │
    ┌──────▼──────┐  ┌──────▼─────┐  ┌────────▼────────┐
    │  STAGE 3a    │  │  STAGE 3b   │  │  STAGE 3c       │  STAGE 3d
    │  UI Schema   │  │  API Schema │  │  DB Schema      │  Auth Rules
    │  (Haiku)     │  │  (Haiku)    │  │  DDL Stmts      │  (Haiku)
    │              │  │             │  │  (Haiku)        │
    └──────┬───────┘  └──────┬──────┘  └────────┬────────┘
           │                 │                  │
    UISchema         APISchema        DatabaseSchema    AuthRules
           │                 │                  │              │
           └─────────────────┼──────────────────┼──────────────┘
                             │
                    SchemaGenerationOutput
                             │
                    ┌────────▼──────────┐
                    │  STAGE 4           │
                    │ Refinement & Cross │
                    │ Layer Consistency  │
                    │ (Sonnet Analysis)  │
                    └────────┬───────────┘
                             │
                       RefinementOutput
                             │
                    ┌────────▼────────────────┐
                    │  STAGE 5                 │
                    │ Validation & Repair Loop│
                    │                          │
                    │ Tier 1: Pydantic         │
                    │ Tier 2: SQLite Runtime   │
                    │ Tier 3: Self-Healing     │
                    │ (Sonnet Repair)          │
                    └────────┬─────────────────┘
                             │
                       ValidationResult
                             │
                    ┌────────▼──────────┐
                    │  PIPELINE STATE    │
                    │  + AUDIT TRAIL     │
                    │  + METRICS         │
                    │  + COST TRACKING   │
                    └────────┬───────────┘
                             │
                    ┌────────▼──────────┐
                    │ VALIDATED CONFIG   │
                    │ READY FOR DEPLOY   │
                    └───────────────────┘
```

---

## 📝 Key Implementation Notes

1. **Error Recovery:** The repair loop is surgical—it fixes ONLY the broken schema block, not the entire pipeline.

2. **Cost Tracking:** Token usage is logged at every LLM call for cost estimation.

3. **Determinism:** Lower temperatures for schema generation ensure reproducible outputs; higher for reasoning phases.

4. **Traceability:** Every object includes metadata for audit trails.

5. **Validation:** All data contracts are strictly enforced via Pydantic V2.

6. **Runtime Proof:** SQLite :memory: databases prove DDL validity without side effects.

This architecture is production-ready for the remaining stages!
