"""
Benchmark evaluation engine.
Runs test cases and tracks metrics.
"""
import time
import json
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from agents.intent_agent import extract_intent
from agents.architect_agent import generate_architecture
from agents.schema_agent import generate_schema
from agents.api_agent import generate_api
from agents.auth_agent import generate_auth
from agents.database_agent import generate_database_code
from agents.ui_agent import generate_ui
from compiler.validation_engine import ValidationEngine
from compiler.repair_engine import RepairEngine
from compiler.execution_simulator import RuntimeSimulator
from compiler.assumption_engine import AssumptionEngine
from compiler.ambiguity_analyzer import AmbiguityAnalyzer


class BenchmarkEvaluator:
    def __init__(self):
        self.results = []
        self.metrics_file = Path(__file__).parent / "metrics.json"

    def run_single_test(self, test_case: dict) -> dict:
        """Run a single test case through the full compiler pipeline."""
        start_time = time.time()
        result = {
            "test_id": test_case["id"],
            "test_name": test_case["name"],
            "prompt": test_case["prompt"],
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "stages": {},
            "validation": None,
            "repair": None,
            "execution": None,
            "assumptions": None,
            "ambiguity": None,
            "errors": [],
            "warnings": [],
            "latency_ms": 0,
        }

        try:
            # Stage 1: Ambiguity Detection
            stage_start = time.time()
            ambiguity_report = AmbiguityAnalyzer.analyze(test_case["prompt"])
            result["ambiguity"] = ambiguity_report
            result["stages"]["ambiguity_ms"] = (time.time() - stage_start) * 1000

            # Stage 2: Intent
            stage_start = time.time()
            intent = extract_intent(test_case["prompt"])
            if "error" in intent:
                result["errors"].append(f"Intent extraction failed: {intent['error']}")
                return result
            result["stages"]["intent_ms"] = (time.time() - stage_start) * 1000

            # Stage 3: Assumptions
            stage_start = time.time()
            assumptions = AssumptionEngine.generate_assumptions(intent, test_case["prompt"])
            result["assumptions"] = assumptions
            result["stages"]["assumptions_ms"] = (time.time() - stage_start) * 1000

            # Stage 4: Architecture
            stage_start = time.time()
            architecture = generate_architecture(intent)
            result["stages"]["architecture_ms"] = (time.time() - stage_start) * 1000

            # Stage 5: Schema
            stage_start = time.time()
            schema = generate_schema(architecture)
            result["stages"]["schema_ms"] = (time.time() - stage_start) * 1000

            # Stage 6: API
            stage_start = time.time()
            api = generate_api(architecture, schema)
            result["stages"]["api_ms"] = (time.time() - stage_start) * 1000

            # Stage 7: Auth
            stage_start = time.time()
            auth = generate_auth(architecture)
            result["stages"]["auth_ms"] = (time.time() - stage_start) * 1000

            # Stage 8: Database Code
            stage_start = time.time()
            db_code = generate_database_code(schema)
            result["stages"]["database_code_ms"] = (time.time() - stage_start) * 1000

            # Stage 9: UI
            stage_start = time.time()
            ui = generate_ui(architecture, api, auth)
            result["stages"]["ui_ms"] = (time.time() - stage_start) * 1000

            generation_result = {
                "intent": intent,
                "architecture": architecture,
                "schema": schema,
                "api": api,
                "auth": auth,
                "database_code": db_code,
                "ui": ui,
            }

            # Stage 10: Validation
            stage_start = time.time()
            validation_report = ValidationEngine.validate(generation_result)
            result["validation"] = validation_report
            result["stages"]["validation_ms"] = (time.time() - stage_start) * 1000

            # Stage 11: Repair (if needed)
            if validation_report["failed"] > 0:
                stage_start = time.time()
                repair_report = RepairEngine.repair(generation_result, validation_report)
                result["repair"] = repair_report
                result["stages"]["repair_ms"] = (time.time() - stage_start) * 1000
                
                # Update generation result with repairs
                generation_result = repair_report["patched_result"]

            # Stage 12: Execution Simulation
            stage_start = time.time()
            exec_report = RuntimeSimulator.simulate(generation_result)
            result["execution"] = exec_report
            result["stages"]["execution_ms"] = (time.time() - stage_start) * 1000

            result["success"] = exec_report["executable"]

            # Collect warnings
            if validation_report.get("warnings"):
                result["warnings"].extend(validation_report["warnings"])
            if exec_report.get("warnings"):
                result["warnings"].extend(exec_report["warnings"])

        except Exception as e:
            result["errors"].append(f"Pipeline failure: {str(e)}")

        result["latency_ms"] = (time.time() - start_time) * 1000
        return result

    def run_benchmark(self, test_cases: List[dict]) -> dict:
        """Run all test cases and aggregate metrics."""
        self.results = []
        
        for test_case in test_cases:
            print(f"Running: {test_case['name']}...")
            result = self.run_single_test(test_case)
            self.results.append(result)

        metrics = self._aggregate_metrics()
        self._save_metrics(metrics)
        return metrics

    def _aggregate_metrics(self) -> dict:
        """Aggregate results into metrics."""
        total = len(self.results)
        successful = sum(1 for r in self.results if r["success"])
        failed = total - successful

        validation_passed = sum(
            1 for r in self.results 
            if r.get("validation") and r["validation"].get("failed", 1) == 0
        )
        
        repairs_attempted = sum(1 for r in self.results if r.get("repair"))
        repairs_successful = sum(
            1 for r in self.results 
            if r.get("repair") and r["repair"]["remaining_failures"] == 0
        )

        executable = sum(
            1 for r in self.results 
            if r.get("execution") and r["execution"].get("executable")
        )

        latencies = [r["latency_ms"] for r in self.results if r["latency_ms"] > 0]
        avg_latency = sum(latencies) / len(latencies) if latencies else 0

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "total_tests": total,
            "successful": successful,
            "failed": failed,
            "success_rate": successful / total if total > 0 else 0,
            "validation_passed": validation_passed,
            "validation_pass_rate": validation_passed / total if total > 0 else 0,
            "repairs_attempted": repairs_attempted,
            "repairs_successful": repairs_successful,
            "repair_success_rate": repairs_successful / repairs_attempted if repairs_attempted > 0 else 0,
            "executable": executable,
            "execution_pass_rate": executable / total if total > 0 else 0,
            "avg_latency_ms": avg_latency,
            "min_latency_ms": min(latencies) if latencies else 0,
            "max_latency_ms": max(latencies) if latencies else 0,
            "results": self.results,
        }

    def _save_metrics(self, metrics: dict):
        """Persist metrics to JSON file."""
        history = []
        if self.metrics_file.exists():
            with open(self.metrics_file, "r") as f:
                history = json.load(f)
        
        history.append(metrics)
        
        # Keep last 100 runs
        history = history[-100:]
        
        with open(self.metrics_file, "w") as f:
            json.dump(history, f, indent=2)

    def get_metrics_history(self) -> List[dict]:
        """Load historical metrics."""
        if self.metrics_file.exists():
            with open(self.metrics_file, "r") as f:
                return json.load(f)
        return []
