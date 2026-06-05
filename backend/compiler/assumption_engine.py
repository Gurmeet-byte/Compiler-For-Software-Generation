"""
Assumption Engine: Generate assumptions for incomplete prompts.
"""


class AssumptionEngine:
    @staticmethod
    def generate_assumptions(intent: dict, prompt: str) -> dict:
        """
        Generate intelligent assumptions for incomplete specifications.
        """
        assumptions = {
            "generated": [],
            "count": 0
        }

        prompt_lower = prompt.lower()

        # Assumption 1: Authentication required if not mentioned
        if "auth" not in prompt_lower and "login" not in prompt_lower:
            assumptions["generated"].append("Authentication system required (JWT-based)")
            assumptions["count"] += 1

        # Assumption 2: Admin role exists
        roles = intent.get("roles", [])
        if "admin" not in [r.lower() for r in roles]:
            assumptions["generated"].append("Admin role created for system management")
            assumptions["count"] += 1

        # Assumption 3: User role exists
        if "user" not in [r.lower() for r in roles]:
            assumptions["generated"].append("Default user role created")
            assumptions["count"] += 1

        # Assumption 4: CRUD operations
        if "crud" not in prompt_lower and "create" not in prompt_lower:
            assumptions["generated"].append("Full CRUD (Create, Read, Update, Delete) operations for all entities")
            assumptions["count"] += 1

        # Assumption 5: Dashboard if not mentioned
        pages = intent.get("pages", [])
        if "dashboard" not in [p.lower() for p in pages]:
            assumptions["generated"].append("Dashboard page for overview and analytics")
            assumptions["count"] += 1

        # Assumption 6: Database for persistence
        if "database" not in prompt_lower:
            assumptions["generated"].append("SQLite database for persistent storage")
            assumptions["count"] += 1

        # Assumption 7: REST API
        if "graphql" not in prompt_lower and "api" not in prompt_lower:
            assumptions["generated"].append("REST API for backend communication")
            assumptions["count"] += 1

        # Assumption 8: Frontend UI framework
        if "react" not in prompt_lower and "vue" not in prompt_lower:
            assumptions["generated"].append("React + Tailwind CSS for frontend")
            assumptions["count"] += 1

        # Assumption 9: Responsive design
        if "mobile" not in prompt_lower and "responsive" not in prompt_lower:
            assumptions["generated"].append("Responsive design for desktop and mobile")
            assumptions["count"] += 1

        # Assumption 10: Standard timestamps
        if "timestamp" not in prompt_lower and "created" not in prompt_lower:
            assumptions["generated"].append("Created_at and updated_at timestamps on all entities")
            assumptions["count"] += 1

        return assumptions
