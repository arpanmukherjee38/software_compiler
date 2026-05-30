# Software Generation Compiler

A highly reliable, deterministic "Software Generation Compiler" that treats open-ended product prompts like a compiler pipeline: converting natural language into a structured, validated, cross-layer consistent configuration that automatically validates its execution capability against a runtime simulation.

## Architecture

The system implements a sophisticated 5-stage pipeline:

### Stage 1: Intent Extraction

Converts raw product prompts into structured intent with:

- Core entities and relationships
- Identified features and capabilities
- User roles and permissions
- Ambiguities and assumptions

**Models:** Claude 3.5 Sonnet (reasoning) → Claude 3.5 Haiku (structured extraction)

### Stage 2: System Design Blueprint

Designs the logical architecture:

- Pages/views with navigation hierarchy
- API endpoint groups and operations
- Database table structure
- Business rules and constraints
- Role-based permission matrices

**Models:** Claude 3.5 Sonnet (architectural reasoning) → Claude 3.5 Haiku (design extraction)

### Stage 3: Schema Generation (Parallel)

Generates all schema layers simultaneously:

- **3a. UI Schema:** Components, routes, form mappings
- **3b. API Schema:** Endpoints, payloads, authentication
- **3c. DB Schema:** DDL statements, constraints, indexes
- **3d. Auth Rules:** Roles, permissions, tokens

**Models:** Claude 3.5 Haiku (deterministic structure generation)

### Stage 4: Refinement & Cross-Layer Consistency

Validates structural integrity:

- API payload fields map to database columns
- UI forms map to API endpoints
- Role definitions match database mappings
- Detects and reports conflicts

**Models:** Claude 3.5 Sonnet (consistency analysis)

### Stage 5: Validation & Self-Healing

Multi-tier validation with repair loop:

- **Tier 1:** Pydantic structural validation
- **Tier 2:** Runtime proof (SQLite :memory: execution)
- **Repair Loop:** Surgical error fixing with max 2 retries per component

**Models:** Claude 3.5 Sonnet (error analysis & repair)

## Tech Stack

- **Backend:** FastAPI + Uvicorn
- **Data Validation:** Pydantic V2
- **LLM Orchestration:** Anthropic SDK (Claude 3.5 Sonnet + Haiku)
- **Runtime Verification:** SQLite in-memory database
- **Configuration:** Python-dotenv for environment management

## Installation

1. Clone the repository:

```bash
git clone <repository>
cd software-compiler
```

2. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment:

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Usage

### Start the server:

```bash
python app/main.py
```

The API will be available at `http://localhost:8000`

### Run full pipeline:

```bash
POST /compile
Content-Type: application/json

{
  "prompt": "Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments."
}
```

### Run specific stages:

```bash
POST /compile/stage1          # Intent extraction only
POST /compile/stage1_stage2   # Intent + Design blueprint
```

### Health check:

```bash
GET /health
```

## Project Structure

```
software-compiler/
├── app/
│   ├── core/
│   │   ├── config.py          # Settings and configuration
│   │   └── llm.py             # LLM client wrapper
│   ├── schemas/
│   │   ├── stage1_intent.py   # Intent extraction data model
│   │   ├── stage2_design.py   # System design data model
│   │   ├── stage3_generation.py # Schema generation data models
│   │   ├── stage4_refinement.py # Refinement data model
│   │   └── pipeline_state.py  # Pipeline state tracking
│   ├── pipeline/
│   │   ├── stage1_extractor.py  # Intent extraction logic
│   │   ├── stage2_designer.py   # System design logic
│   │   ├── stage3_generator.py  # Schema generation (TO BUILD)
│   │   ├── stage4_refiner.py    # Refinement logic (TO BUILD)
│   │   └── manager.py           # Pipeline orchestration (TO BUILD)
│   ├── engine/
│   │   ├── validator.py       # Pydantic & logic validation
│   │   ├── runtime_proof.py   # SQLite runtime verification
│   │   └── repair.py          # Self-healing repair loop
│   ├── evaluation/
│   │   ├── dataset.py         # 20 test vectors
│   │   └── runner.py          # Metrics tracking
│   └── main.py                # FastAPI application
├── tests/
│   └── test_pipeline.py
├── requirements.txt
├── .env.example
└── README.md
```

## Pydantic Data Models

The system uses strict Pydantic V2 models as data contracts between stages:

- **IntentExtraction:** Stage 1 output
- **SystemDesignBlueprint:** Stage 2 output
- **SchemaGenerationOutput:** Stage 3 output (UI, API, DB, Auth schemas)
- **RefinementOutput:** Stage 4 output
- **PipelineState:** Overall pipeline state and execution tracking

All models enforce:

- Required fields with specific types
- Valid value constraints
- Nested object validation
- Enum value checking

## Coming Next

- [ ] Stage 3: Schema Generation (UI, API, DB, Auth parallel generation)
- [ ] Stage 4: Cross-layer Refinement with consistency checking
- [ ] Stage 5: Runtime Proof + Self-Healing Repair Loop
- [ ] Pipeline Manager: Full orchestration and state management
- [ ] Engine: Validator, Runtime Proof, Repair system
- [ ] Evaluation: Dataset (20 test vectors) + Metrics runner
- [ ] Tests: Comprehensive unit and integration tests

## Development Notes

### Key Design Principles

1. **Determinism:** Using lower temperature for structured generation, higher for reasoning
2. **Surgical Repair:** Errors trigger targeted fixes, not full pipeline reruns
3. **Strict Contracts:** All data between stages validated via Pydantic
4. **Runtime Verification:** SQLite execution proves database schema validity
5. **Cost Awareness:** Token tracking and estimated cost reporting

### Model Usage

- **Claude 3.5 Sonnet:** Reasoning tasks (Stage 1 analysis, Stage 2 architecture, Stage 4 consistency, Stage 5 repair)
- **Claude 3.5 Haiku:** Deterministic structure generation (Stage 1 extraction, Stage 3 schemas)

## License

TBD
