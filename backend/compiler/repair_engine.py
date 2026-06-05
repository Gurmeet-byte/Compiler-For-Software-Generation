"""
Repair Engine: Surgical repairs for validation failures.
"""


class RepairEngine:
    @staticmethod
    def repair(generation_result: dict, validation_report: dict) -> dict:
        """
        Repair failed validations.
        Patches only affected sections, never regenerates entire app.
        """
        report = {
            "issues_detected": validation_report.get("failed", 0),
            "issues_repaired": 0,
            "repair_actions": [],
            "remaining_failures": 0,
            "patched_result": generation_result.copy()
        }

        errors = validation_report.get("errors", [])
        warnings = validation_report.get("warnings", [])

        # Repair 1: Missing entities in schema
        for error in errors:
            if "Entity" in error and "not found in schema" in error:
                # Extract entity name
                entity_name = error.split("'")[1] if "'" in error else ""
                if entity_name:
                    # Add to schema
                    schema = report["patched_result"].get("schema", {})
                    tables = schema.get("tables", [])
                    
                    # Check if already exists
                    if not any(t.get("name") == entity_name for t in tables):
                        new_table = {
                            "name": entity_name,
                            "fields": [
                                {"name": "id", "type": "Integer", "primary_key": True},
                                {"name": "created_at", "type": "DateTime", "nullable": False}
                            ],
                            "relations": []
                        }
                        tables.append(new_table)
                        report["issues_repaired"] += 1
                        report["repair_actions"].append(f"Added missing entity '{entity_name}' to schema")

        # Repair 2: Missing auth endpoints
        for error in errors:
            if "auth endpoints" in error:
                api = report["patched_result"].get("api", {})
                endpoints = api.get("endpoints", [])
                
                # Add auth endpoints if missing
                if not any("login" in e.get("path", "").lower() for e in endpoints):
                    endpoints.append({
                        "path": "/api/auth/login",
                        "method": "POST",
                        "description": "User login",
                        "auth_required": False,
                        "roles": []
                    })
                    report["issues_repaired"] += 1
                    report["repair_actions"].append("Added login endpoint")
                
                if not any("register" in e.get("path", "").lower() for e in endpoints):
                    endpoints.append({
                        "path": "/api/auth/register",
                        "method": "POST",
                        "description": "User registration",
                        "auth_required": False,
                        "roles": []
                    })
                    report["issues_repaired"] += 1
                    report["repair_actions"].append("Added register endpoint")

        # Repair 3: Missing roles in auth
        for error in errors:
            if "Auth missing roles" in error:
                auth = report["patched_result"].get("auth", {})
                arch = report["patched_result"].get("architecture", {})
                arch_roles = arch.get("roles", [])
                auth_roles = auth.get("roles", [])
                
                for role in arch_roles:
                    if role not in auth_roles:
                        auth_roles.append(role)
                        report["issues_repaired"] += 1
                        report["repair_actions"].append(f"Added role '{role}' to auth config")

        # Calculate remaining failures after repair
        report["remaining_failures"] = validation_report.get("failed", 0) - report["issues_repaired"]
        
        return report
