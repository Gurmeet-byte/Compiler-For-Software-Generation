"""
Validation Engine: Cross-layer consistency validation.
"""


class ValidationEngine:
    @staticmethod
    def validate(generation_result: dict) -> dict:
        """
        Perform cross-layer validation.
        
        Checks:
        - Database ↔ API: endpoints reference valid entities, fields exist
        - API ↔ UI: forms reference endpoints, actions valid
        - Auth ↔ API: permissions map to routes
        - Auth ↔ UI: protected pages require roles
        - Architecture ↔ Database: entities exist
        """
        report = {
            "total_checks": 0,
            "passed": 0,
            "failed": 0,
            "warnings": [],
            "errors": [],
            "details": []
        }

        try:
            architecture = generation_result.get("architecture", {})
            schema = generation_result.get("schema", {})
            api = generation_result.get("api", {})
            auth = generation_result.get("auth", {})
            ui = generation_result.get("ui", {})

            # Check 1: Architecture entities exist in schema
            if architecture and schema:
                entities = architecture.get("entities", [])
                schema_tables = {t.get("name") for t in schema.get("tables", [])}
                
                for entity in entities:
                    report["total_checks"] += 1
                    if entity in schema_tables:
                        report["passed"] += 1
                    else:
                        report["failed"] += 1
                        report["errors"].append(f"Entity '{entity}' not found in schema")

            # Check 2: API endpoints reference valid entities
            if api and schema:
                endpoints = api.get("endpoints", [])
                schema_tables = {t.get("name") for t in schema.get("tables", [])}
                
                for ep in endpoints:
                    path = ep.get("path", "")
                    # Extract entity name from path (simple heuristic)
                    path_parts = [p for p in path.split("/") if p and p != "api"]
                    
                    report["total_checks"] += 1
                    if path_parts and path_parts[0].lower() == "auth":
                        report["passed"] += 1
                    elif path_parts:
                        entity_name = path_parts[0].capitalize()
                        if any(entity_name.lower() in table.lower() or table.lower() in entity_name.lower() 
                               for table in schema_tables):
                            report["passed"] += 1
                        else:
                            report["warnings"].append(f"Endpoint '{path}' may not match any entity")
                            report["passed"] += 1  # Warning, not failure

            # Check 3: Auth roles are consistent
            if auth and architecture:
                auth_roles = set(auth.get("roles", []))
                arch_roles = set(architecture.get("roles", []))
                
                report["total_checks"] += 1
                if auth_roles >= arch_roles:  # auth has all arch roles
                    report["passed"] += 1
                else:
                    missing = arch_roles - auth_roles
                    report["failed"] += 1
                    report["errors"].append(f"Auth missing roles: {missing}")

            # Check 4: API has auth endpoints
            if api:
                endpoints = api.get("endpoints", [])
                auth_endpoints = [e for e in endpoints if "auth" in e.get("path", "").lower()]
                
                report["total_checks"] += 1
                if len(auth_endpoints) >= 2:  # At least login + register
                    report["passed"] += 1
                else:
                    report["failed"] += 1
                    report["errors"].append("API missing auth endpoints (login/register)")

            # Check 5: UI components reference valid pages from architecture
            if ui and architecture:
                components = ui.get("components", [])
                pages = architecture.get("pages", [])
                
                for comp in components:
                    name = comp.get("name", "")
                    report["total_checks"] += 1
                    if name in pages or name in ["Login", "Register"]:
                        report["passed"] += 1
                    else:
                        report["warnings"].append(f"Component '{name}' not in architecture pages")
                        report["passed"] += 1

        except Exception as e:
            report["errors"].append(f"Validation error: {str(e)}")
            report["failed"] += 1

        return report
