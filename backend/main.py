import uuid
import json
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel

from agents.intent_agent import extract_intent
from agents.architect_agent import generate_architecture
from agents.schema_agent import generate_schema
from agents.api_agent import generate_api
from agents.auth_agent import generate_auth
from agents.database_agent import generate_database_code
from agents.ui_agent import generate_ui
from assembler import build_project_zip

# Compiler engines
from engines.validation_engine import ValidationEngine
from engines.repair_engine import RepairEngine
from engines.runtime_simulator import RuntimeSimulator
from engines.assumption_engine import AssumptionEngine
from engines.ambiguity_analyzer import AmbiguityAnalyzer
from engines.benchmark import BenchmarkFramework

# In-memory project store (replace with a DB for production)
projects: dict[str, dict] = {}

app = FastAPI(title="AI Software Compiler", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    prompt: str


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "running", "service": "AI Software Compiler", "version": "2.0.0"}


# ── Streaming generation endpoint ─────────────────────────────────────────────

@app.post("/api/generate/stream")
async def generate_stream(request: GenerateRequest):
    """
    Full compiler pipeline with streaming progress.
    Flow: Prompt → Intent IR → Ambiguity Analysis → Architecture → Schemas → 
          Validation → Repair → Execution Simulation → Complete
    """

    async def event_stream():
        result = {}
        project_id = str(uuid.uuid4())
        start_time = time.time()

        def emit(step: str, status: str, data: dict = None):
            payload = {"step": step, "status": status}
            if data:
                payload["data"] = data
            return json.dumps(payload) + "\n"

        # ── STAGE 1: Ambiguity Analysis ──────────────────────────────────────
        yield emit("ambiguity_analysis", "running")
        try:
            analyzer = AmbiguityAnalyzer()
            # Run preliminary analysis on raw prompt
            ambiguity_report = analyzer.analyze(request.prompt, {})
            result["ambiguity_analysis"] = ambiguity_report
            yield emit("ambiguity_analysis", "done", ambiguity_report)
        except Exception as e:
            yield emit("ambiguity_analysis", "error", {"error": str(e)})

        # ── STAGE 2: Intent Extraction ───────────────────────────────────────
        yield emit("intent", "running")
        try:
            intent = extract_intent(request.prompt)
            result["intent"] = intent
            yield emit("intent", "done", intent)
        except Exception as e:
            yield emit("intent", "error", {"error": str(e)})
            return

        # ── STAGE 3: Assumption Generation ───────────────────────────────────
        yield emit("assumptions", "running")
        try:
            assumption_engine = AssumptionEngine()
            assumptions = assumption_engine.analyze_and_generate_assumptions(request.prompt, intent)
            result["assumptions"] = assumptions
            yield emit("assumptions", "done", assumptions)
        except Exception as e:
            yield emit("assumptions", "error", {"error": str(e)})

        # ── STAGE 4: Architecture ────────────────────────────────────────────
        yield emit("architecture", "running")
        try:
            architecture = generate_architecture(intent)
            result["architecture"] = architecture
            yield emit("architecture", "done", architecture)
        except Exception as e:
            yield emit("architecture", "error", {"error": str(e)})
            return

        # ── STAGE 5: Database Schema ─────────────────────────────────────────
        yield emit("schema", "running")
        try:
            schema = generate_schema(architecture)
            result["schema"] = schema
            yield emit("schema", "done", schema)
        except Exception as e:
            yield emit("schema", "error", {"error": str(e)})
            return

        # ── STAGE 6: API Spec ────────────────────────────────────────────────
        yield emit("api", "running")
        try:
            api_spec = generate_api(architecture, schema)
            result["api"] = api_spec
            yield emit("api", "done", api_spec)
        except Exception as e:
            yield emit("api", "error", {"error": str(e)})
            return

        # ── STAGE 7: Auth Config ─────────────────────────────────────────────
        yield emit("auth", "running")
        try:
            auth_config = generate_auth(architecture)
            result["auth"] = auth_config
            yield emit("auth", "done", auth_config)
        except Exception as e:
            yield emit("auth", "error", {"error": str(e)})
            return

        # ── STAGE 8: Database Code ───────────────────────────────────────────
        yield emit("database_code", "running")
        try:
            db_code = generate_database_code(schema)
            result["database_code"] = db_code
            yield emit("database_code", "done", db_code)
        except Exception as e:
            yield emit("database_code", "error", {"error": str(e)})
            return

        # ── STAGE 9: UI Components ───────────────────────────────────────────
        yield emit("ui", "running")
        try:
            ui = generate_ui(architecture, api_spec, auth_config)
            result["ui"] = ui
            yield emit("ui", "done", ui)
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                yield emit("ui", "error", {"error": "Gemini rate limit hit even after retries. Wait ~1 minute and try again."})
            else:
                yield emit("ui", "error", {"error": err_str})
            return

        # ── STAGE 10: Validation ─────────────────────────────────────────────
        yield emit("validation", "running")
        try:
            validator = ValidationEngine()
            validation_report = validator.validate_all(result)
            result["validation_report"] = validation_report
            yield emit("validation", "done", validation_report)
        except Exception as e:
            yield emit("validation", "error", {"error": str(e)})
            return

        # ── STAGE 11: Repair (if needed) ─────────────────────────────────────
        if not validation_report.get("valid", False):
            yield emit("repair", "running")
            try:
                repair_engine = RepairEngine()
                repair_report = repair_engine.repair(result, validation_report)
                result["repair_report"] = repair_report
                
                # Apply repairs
                repaired = repair_report.get("repaired_artifacts", {})
                for key, value in repaired.items():
                    result[key] = value
                
                yield emit("repair", "done", repair_report)
                
                # Re-validate after repair
                yield emit("revalidation", "running")
                revalidation_report = validator.validate_all(result)
                result["revalidation_report"] = revalidation_report
                yield emit("revalidation", "done", revalidation_report)
                
            except Exception as e:
                yield emit("repair", "error", {"error": str(e)})
        else:
            yield emit("repair", "skipped", {"reason": "No validation errors"})

        # ── STAGE 12: Execution Simulation ───────────────────────────────────
        yield emit("execution_simulation", "running")
        try:
            simulator = RuntimeSimulator()
            execution_report = simulator.simulate(result)
            result["execution_report"] = execution_report
            yield emit("execution_simulation", "done", execution_report)
        except Exception as e:
            yield emit("execution_simulation", "error", {"error": str(e)})

        # ── COMPLETE ─────────────────────────────────────────────────────────
        total_time = time.time() - start_time
        
        # Save project
        projects[project_id] = result

        yield json.dumps({
            "step": "complete",
            "status": "done",
            "project_id": project_id,
            "app_name": result["intent"].get("app_name", "MyApp"),
            "compilation_time_seconds": total_time,
            "summary": {
                "pages": result["architecture"].get("pages", []),
                "entities": result["architecture"].get("entities", []),
                "endpoints": len(result["api"].get("endpoints", [])),
                "components": len(result["ui"].get("components", [])),
                "validation_passed": result.get("validation_report", {}).get("valid", False),
                "execution_passed": result.get("execution_report", {}).get("executable", False),
                "assumptions_made": len(result.get("assumptions", {}).get("assumptions", [])),
                "ambiguity_score": result.get("ambiguity_analysis", {}).get("ambiguity_score", 0),
            }
        }) + "\n"

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")


# ── Non-streaming generation endpoint ────────────────────────────────────────

@app.post("/api/generate")
async def generate(request: GenerateRequest):
    """Run the full pipeline and return complete result in one response."""
    project_id = str(uuid.uuid4())
    try:
        intent = extract_intent(request.prompt)
        architecture = generate_architecture(intent)
        schema = generate_schema(architecture)
        api_spec = generate_api(architecture, schema)
        auth_config = generate_auth(architecture)
        db_code = generate_database_code(schema)
        ui = generate_ui(architecture, api_spec, auth_config)

        result = {
            "project_id": project_id,
            "intent": intent,
            "architecture": architecture,
            "schema": schema,
            "api": api_spec,
            "auth": auth_config,
            "database_code": db_code,
            "ui": ui,
        }
        projects[project_id] = result
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Project management ────────────────────────────────────────────────────────

@app.get("/api/projects")
def list_projects():
    return [
        {
            "project_id": pid,
            "app_name": data.get("intent", {}).get("app_name", "Unnamed"),
            "pages": data.get("architecture", {}).get("pages", []),
            "entities": data.get("architecture", {}).get("entities", []),
        }
        for pid, data in projects.items()
    ]


@app.get("/api/projects/{project_id}")
def get_project(project_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    return projects[project_id]


@app.get("/api/projects/{project_id}/download")
def download_project(project_id: str):
    """Download the generated project as a zip file."""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    zip_bytes = build_project_zip(projects[project_id])
    app_name = projects[project_id].get("intent", {}).get("app_name", "project")
    filename = f"{app_name.lower().replace(' ', '-')}.zip"

    import tempfile, os
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    tmp.write(zip_bytes)
    tmp.close()

    return FileResponse(
        path=tmp.name,
        media_type="application/zip",
        filename=filename,
        background=None
    )


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    del projects[project_id]
    return {"deleted": True}


# ── Benchmark endpoints ───────────────────────────────────────────────────────

from benchmark.test_cases import REALISTIC_PROMPTS, EDGE_CASE_PROMPTS
from benchmark.evaluator import BenchmarkEvaluator

benchmark_evaluator = BenchmarkEvaluator()


@app.get("/api/benchmark/test-cases")
def get_test_cases():
    """Get all available test cases."""
    return {
        "realistic": REALISTIC_PROMPTS,
        "edge_cases": EDGE_CASE_PROMPTS,
    }


@app.post("/api/benchmark/run")
async def run_benchmark(request: dict):
    """Run benchmark evaluation on selected test cases."""
    test_type = request.get("type", "realistic")  # "realistic" | "edge_cases" | "all"
    
    test_cases = []
    if test_type in ["realistic", "all"]:
        test_cases.extend(REALISTIC_PROMPTS)
    if test_type in ["edge_cases", "all"]:
        test_cases.extend(EDGE_CASE_PROMPTS)
    
    metrics = benchmark_evaluator.run_benchmark(test_cases)
    return metrics


@app.get("/api/benchmark/metrics")
def get_benchmark_metrics():
    """Get current and historical benchmark metrics."""
    history = benchmark_evaluator.get_metrics_history()
    current = history[-1] if history else None
    return {
        "current": current,
        "history": history,
    }


# ── Benchmark endpoints ───────────────────────────────────────────────────────

@app.post("/api/benchmark/run")
async def run_benchmark(category: str = "realistic"):
    """Run benchmark suite. Category: realistic | edge_case | all"""
    benchmark = BenchmarkFramework()
    
    def generator_func(prompt: str):
        """Simplified generator for benchmarking."""
        try:
            intent = extract_intent(prompt)
            architecture = generate_architecture(intent)
            schema = generate_schema(architecture)
            api_spec = generate_api(architecture, schema)
            auth_config = generate_auth(architecture)
            db_code = generate_database_code(schema)
            ui = generate_ui(architecture, api_spec, auth_config)
            
            result = {
                "intent": intent,
                "architecture": architecture,
                "schema": schema,
                "api": api_spec,
                "auth": auth_config,
                "database_code": db_code,
                "ui": ui,
            }
            
            # Run validation
            validator = ValidationEngine()
            validation_report = validator.validate_all(result)
            result["validation_report"] = validation_report
            
            # Run execution simulation
            simulator = RuntimeSimulator()
            execution_report = simulator.simulate(result)
            result["execution_report"] = execution_report
            
            return {
                "success": True,
                "validation_report": validation_report,
                "execution_report": execution_report,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "validation_report": {"valid": False, "errors": [str(e)]},
                "execution_report": {"executable": False, "failed_checks": [str(e)]},
            }
    
    report = benchmark.run_benchmark(generator_func, category)
    return report


@app.get("/api/benchmark/history")
def get_benchmark_history():
    """Get all benchmark run history."""
    benchmark = BenchmarkFramework()
    return benchmark.get_history()


@app.get("/api/benchmark/latest")
def get_latest_benchmark():
    """Get most recent benchmark run."""
    benchmark = BenchmarkFramework()
    return benchmark.get_latest()
