# AI Software Compiler

A production-grade compiler that transforms natural language into validated, executable full-stack applications.

## What is this?

This is **not** a code generator. It's a **compiler** for software.

Traditional compilers transform source code (C, Java) into executable binaries through multiple phases: parsing, IR generation, optimization, validation, and code generation.

This system applies the same rigor to natural language → software transformation:

```
Natural Language → Intent IR → Architecture → Schema Generation
                                             ↓
                    Validation ← Schemas Generated
                         ↓
                    Repair Engine (if validation fails)
                         ↓
                  Execution Simulation → Executable App
```

## Architecture

```
AI-Software-Compiler/
├── backend/                    # FastAPI + Compiler Pipeline
│   ├── main.py                 # HTTP API
│   ├── config.py               # Configuration
│   ├── agents/                 # Generation Agents
│   │   ├── intent_agent.py            # Natural Language → Intent IR
│   │   ├── architect_agent.py         # Architecture generation
│   │   ├── schema_agent.py            # Database schema
│   │   ├── api_agent.py               # REST API spec
│   │   ├── auth_agent.py              # Auth configuration
│   │   ├── database_agent.py          # SQLAlchemy ORM models
│   │   └── ui_agent.py                # React UI components
│   ├── compiler/              # Compiler Modules
│   │   ├── validation_engine.py       # Cross-layer validation
│   │   ├── repair_engine.py           # Auto-repair failed validations
│   │   ├── execution_simulator.py     # Execution verification
│   │   ├── assumption_engine.py       # Generate assumptions from vague input
│   │   └── ambiguity_analyzer.py      # Detect conflicts and ambiguity
│   ├── benchmark/             # Evaluation Framework
│   │   ├── test_cases.py              # Realistic + edge-case prompts
│   │   ├── evaluator.py               # Automated benchmark runner
│   │   └── metrics.json               # Historical metrics
│   ├── assembler.py           # Project packaging
│   ├── schemas/               # Pydantic models
│   └── validators/            # Schema validators
└── frontend/                  # React + Vite + Tailwind UI
    └── src/
        ├── pages/
        │   ├── Home.jsx              # Landing
        │   ├── Generate.jsx          # Compilation interface
        │   ├── Projects.jsx          # Project list
        │   ├── ProjectDetail.jsx     # Project inspector
        │   ├── CompilerView.jsx      # Pipeline visualization
        │   └── Benchmark.jsx         # Evaluation dashboard
        └── components/
            └── Layout.jsx            # Navigation
```

## Compiler Phases

### 1. Ambiguity Detection
Analyzes input for conflicts, vague requirements, and contradictions.

### 2. Intent IR (Intermediate Representation)
Extracts structured requirements from natural language.

### 3. Assumption Generation
Infers missing requirements (auth, roles, defaults) when prompt is incomplete.

### 4. Architecture Generation
Produces pages, entities, roles.

### 5. Schema Generation
- Database schema (tables, fields, relations)
- API schema (endpoints, methods, auth)
- Auth schema (roles, permissions, routes)

### 6. Code Generation
- SQLAlchemy ORM models + migration SQL
- React + Tailwind UI components

### 7. Validation Engine
Cross-layer consistency checks:
- Database ↔ API (fields exist, references valid)
- API ↔ UI (forms match endpoints)
- Auth ↔ API (permissions map to routes)
- Auth ↔ UI (protected pages enforce roles)
- Architecture ↔ Database (entities exist)

### 8. Repair Engine
If validation fails, surgically patches the affected layer without regenerating the entire app.

### 9. Execution Simulation
Verifies generated code is executable:
- SQLAlchemy models compile
- API routes are constructible
- UI component tree renders
- Auth rules resolve

### 10. Output
Downloadable ZIP with complete full-stack project.

## Running

### Backend
```bash
cd backend
venv\Scripts\activate  # or source venv/bin/activate on Linux/Mac
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

## API Endpoints

### Generation
- `POST /api/generate` — Full pipeline (single response)
- `POST /api/generate/stream` — Streaming pipeline with live progress

### Projects
- `GET /api/projects` — List all projects
- `GET /api/projects/{id}` — Get project details
- `GET /api/projects/{id}/download` — Download project ZIP
- `DELETE /api/projects/{id}` — Delete project

### Benchmarking
- `GET /api/benchmark/test-cases` — Get all test cases
- `POST /api/benchmark/run` — Run benchmark evaluation
- `GET /api/benchmark/metrics` — Get metrics history

## Features

### ✅ Cross-Layer Validation
Every layer is validated against every other layer for consistency.

### ✅ Auto-Repair
When validation fails, the repair engine patches only the broken parts.

### ✅ Execution Verification
Generated code is verified to be compilable and executable.

### ✅ Assumption Engine
Incomplete prompts are enhanced with intelligent assumptions.

### ✅ Ambiguity Detection
Conflicting or vague requirements are flagged before generation.

### ✅ Benchmark Framework
10 realistic + 10 edge-case test prompts with automated evaluation.

### ✅ Compiler Pipeline Visualization
Inspect every stage: Intent IR → Architecture → Validation → Repair → Execution.

## Example Prompts

**Realistic:**
```
Build a CRM with contacts, deals, pipeline stages, and activity tracking.
Roles: admin, sales rep, manager. Dashboard with conversion metrics.
```

**Edge Case (Conflicting):**
```
Build a CRM where users can delete contacts but users cannot delete any records.
```

**Edge Case (Vague):**
```
Make something for managing stuff.
```

The compiler handles all of these, flagging ambiguity and generating assumptions where needed.

## Metrics Tracked

- Success rate
- Validation pass rate
- Repair success rate
- Execution pass rate
- Average latency
- Min/max latency

## What Gets Generated

For any prompt, the compiler produces:

### Backend
- FastAPI app with auth routes
- SQLAlchemy ORM models
- SQL migration script
- Full CRUD API
- JWT authentication
- Role-based access control

### Frontend
- React + Vite + Tailwind setup
- Login/Register pages
- All app-specific pages
- Forms, tables, buttons
- Auth context
- API integration via Axios

### Metadata
- Intent IR (JSON)
- Architecture (JSON)
- Validation report
- Repair report (if repairs were made)
- Execution report
- Assumptions (if generated)

## Philosophy

This project treats natural language → software as a **compilation problem**:

- **Determinism**: Same input → same output
- **Validation**: Multi-pass consistency checks
- **Repairability**: Surgical fixes, not full regeneration
- **Execution awareness**: Verify generated code is runnable
- **Observable IR**: Inspect intermediate representations at every stage

The goal is production-grade reliability, not just "code that looks right."
