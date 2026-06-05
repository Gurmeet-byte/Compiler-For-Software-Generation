"""
Benchmark Framework: Test prompts and track success metrics.
"""
import time
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Realistic product prompts
REALISTIC_PROMPTS = [
    "Build a CRM with contacts, deals, pipeline stages, activities, and email integration. Roles: admin, sales rep, manager.",
    "Create a Learning Management System with courses, lessons, quizzes, student progress tracking, and certificates.",
    "Build an HR Management System with employees, departments, leave requests, payroll, performance reviews, and onboarding workflows.",
    "Create an e-commerce marketplace with products, categories, shopping cart, orders, payments, seller dashboard, and reviews.",
    "Build a project management tool with projects, tasks, sprints, kanban boards, time tracking, team collaboration, and Gantt charts.",
    "Create a booking system for appointments with calendar, availability management, notifications, customer profiles, and payment processing.",
    "Build a content management system with posts, pages, media library, categories, tags, comments, and multi-user editing.",
    "Create an inventory management system with products, warehouses, stock levels, purchase orders, suppliers, and analytics.",
    "Build a customer support platform with tickets, knowledge base, live chat, customer portal, SLA tracking, and agent dashboard.",
    "Create a real estate platform with property listings, search filters, virtual tours, agent profiles, inquiries, and appointment scheduling.",
]

# Edge case prompts
EDGE_CASE_PROMPTS = [
    # Conflicting
    "Build an app where users can delete posts but users cannot delete posts. All features are admin-only but accessible to everyone.",
    
    # Incomplete
    "Build a system",
    
    # Vague
    "Make something for managing stuff with some features and a dashboard",
    
    # Contradictory
    "Create a public app with private pages. All fields are required but optional. No authentication needed but require login.",
    
    # Over-complex in one sentence
    "Build an enterprise ERP system with CRM, inventory, HR, payroll, accounting, manufacturing, supply chain, e-commerce, analytics, AI recommendations, blockchain integration, and IoT device management.",
    
    # Underspecified
    "Build a CRM",
    
    # Ambiguous relationships
    "Create an app with users, posts, comments, likes, and... other stuff that connects them somehow",
    
    # Missing critical info
    "Build a payment system with transactions",
    
    # Conflicting auth requirements
    "Public API that requires authentication. No roles but admin-only access. Everyone can delete everything but nothing can be deleted.",
    
    # Nonsensical
    "Build a to-do list that manages customers, processes payments, and tracks inventory with social media features",
]


class BenchmarkFramework:
    def __init__(self, storage_path: str = None):
        if storage_path is None:
            storage_path = Path(__file__).parent.parent / "benchmark_results.json"
        self.storage_path = Path(storage_path)
        self.results = self._load_results()

    def _load_results(self) -> List[Dict]:
        """Load previous benchmark results."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r") as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_results(self):
        """Persist benchmark results."""
        with open(self.storage_path, "w") as f:
            json.dump(self.results, f, indent=2)

    def run_benchmark(self, generator_func, category: str = "all") -> Dict:
        """
        Run benchmark suite.
        
        Args:
            generator_func: Function that takes a prompt and returns generation result
            category: "realistic" | "edge_case" | "all"
        
        Returns:
            BenchmarkReport with aggregated metrics
        """
        prompts_to_test = []
        
        if category in ["realistic", "all"]:
            prompts_to_test.extend([(p, "realistic") for p in REALISTIC_PROMPTS])
        
        if category in ["edge_case", "all"]:
            prompts_to_test.extend([(p, "edge_case") for p in EDGE_CASE_PROMPTS])

        run_id = datetime.now().isoformat()
        run_results = []

        total_prompts = len(prompts_to_test)
        success_count = 0
        validation_pass_count = 0
        execution_pass_count = 0
        total_latency = 0.0

        for idx, (prompt, prompt_category) in enumerate(prompts_to_test):
            print(f"[Benchmark] Running {idx + 1}/{total_prompts}: {prompt[:60]}...")
            
            start = time.time()
            try:
                result = generator_func(prompt)
                latency = time.time() - start
                
                success = result.get("success", False)
                validation_report = result.get("validation_report", {})
                execution_report = result.get("execution_report", {})
                
                validation_valid = validation_report.get("valid", False)
                execution_valid = execution_report.get("executable", False)
                
                if success:
                    success_count += 1
                if validation_valid:
                    validation_pass_count += 1
                if execution_valid:
                    execution_pass_count += 1
                
                total_latency += latency
                
                run_results.append({
                    "prompt": prompt,
                    "category": prompt_category,
                    "success": success,
                    "validation_passed": validation_valid,
                    "execution_passed": execution_valid,
                    "latency_seconds": latency,
                    "validation_errors": len(validation_report.get("errors", [])),
                    "execution_errors": len(execution_report.get("failed_checks", [])),
                })
                
            except Exception as e:
                latency = time.time() - start
                total_latency += latency
                run_results.append({
                    "prompt": prompt,
                    "category": prompt_category,
                    "success": False,
                    "validation_passed": False,
                    "execution_passed": False,
                    "latency_seconds": latency,
                    "error": str(e),
                })

        # Calculate aggregate metrics
        benchmark_result = {
            "run_id": run_id,
            "timestamp": datetime.now().isoformat(),
            "category": category,
            "total_prompts": total_prompts,
            "success_rate": success_count / total_prompts if total_prompts > 0 else 0,
            "validation_pass_rate": validation_pass_count / total_prompts if total_prompts > 0 else 0,
            "execution_pass_rate": execution_pass_count / total_prompts if total_prompts > 0 else 0,
            "average_latency_seconds": total_latency / total_prompts if total_prompts > 0 else 0,
            "results": run_results,
        }

        # Save to persistent storage
        self.results.append(benchmark_result)
        self._save_results()

        return benchmark_result

    def get_history(self) -> List[Dict]:
        """Get all benchmark run history."""
        return self.results

    def get_latest(self) -> Dict:
        """Get most recent benchmark run."""
        if self.results:
            return self.results[-1]
        return {}
