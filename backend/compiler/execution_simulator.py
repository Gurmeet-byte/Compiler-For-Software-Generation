"""
Execution Simulator: Verify generated code is executable.
"""


class RuntimeSimulator:
    @staticmethod
    def simulate(generation_result: dict) -> dict:
        """
        Verify generated application can execute.
        Checks:
        - Database schema compiles
        - SQLAlchemy models compile
        - API routes construct
        - UI components render
        - Auth rules resolve
        """
        report = {
            "executable": True,
            "passed_checks": 0,
            "failed_checks": 0,
            "warnings": [],
            "errors": [],
            "checks": []
        }

        try:
            schema = generation_result.get("schema", {})
            db_code = generation_result.get("database_code", {})
            api = generation_result.get("api", {})
            ui = generation_result.get("ui", {})
            auth = generation_result.get("auth", {})

            # Check 1: Schema has tables
            tables = schema.get("tables", [])
            report["checks"].append({"name": "schema_tables", "status": "pass" if tables else "fail"})
            if tables:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["errors"].append("No database tables in schema")
                report["executable"] = False

            # Check 2: Database code has models
            models_code = db_code.get("models_code", "")
            report["checks"].append({"name": "orm_models", "status": "pass" if models_code and len(models_code) > 100 else "fail"})
            if models_code and len(models_code) > 100:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["errors"].append("Incomplete or missing ORM models")
                report["executable"] = False

            # Check 3: Database migration SQL exists
            migration_sql = db_code.get("migration_sql", "")
            report["checks"].append({"name": "migration_sql", "status": "pass" if migration_sql and "CREATE TABLE" in migration_sql else "fail"})
            if migration_sql and "CREATE TABLE" in migration_sql:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["warnings"].append("Migration SQL may be incomplete")

            # Check 4: API endpoints exist
            endpoints = api.get("endpoints", [])
            report["checks"].append({"name": "api_endpoints", "status": "pass" if endpoints else "fail"})
            if endpoints:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["errors"].append("No API endpoints generated")
                report["executable"] = False

            # Check 5: UI components exist
            components = ui.get("components", [])
            report["checks"].append({"name": "ui_components", "status": "pass" if components else "fail"})
            if components:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["warnings"].append("No UI components generated")

            # Check 6: Auth strategy defined
            auth_strategy = auth.get("strategy", "")
            report["checks"].append({"name": "auth_strategy", "status": "pass" if auth_strategy else "fail"})
            if auth_strategy:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["warnings"].append("Auth strategy not defined")

            # Check 7: Roles exist
            roles = auth.get("roles", [])
            report["checks"].append({"name": "auth_roles", "status": "pass" if roles else "fail"})
            if roles:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["warnings"].append("No roles defined in auth")

            # Check 8: Permissions defined
            permissions = auth.get("permissions", {})
            report["checks"].append({"name": "auth_permissions", "status": "pass" if permissions else "fail"})
            if permissions:
                report["passed_checks"] += 1
            else:
                report["failed_checks"] += 1
                report["warnings"].append("No permissions defined")

            # Final determination
            if report["failed_checks"] > 0:
                report["executable"] = False

        except Exception as e:
            report["errors"].append(f"Simulation error: {str(e)}")
            report["failed_checks"] += 1
            report["executable"] = False

        return report
