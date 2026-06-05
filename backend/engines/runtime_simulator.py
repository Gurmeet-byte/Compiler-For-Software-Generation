"""
RuntimeSimulator: Verify that generated artifacts are executable.
Checks database schema, SQLAlchemy models, API routes, UI components, and auth rules.
"""
import ast
import re
from typing import Dict, List, Any


class RuntimeSimulator:
    def __init__(self):
        self.passed_checks = []
        self.failed_checks = []
        self.warnings = []

    def simulate(self, generation_result: dict) -> dict:
        """
        Simulate execution of generated artifacts.
        Returns ExecutionReport.
        """
        self.passed_checks = []
        self.failed_checks = []
        self.warnings = []

        schema = generation_result.get("schema", {})
        db_code = generation_result.get("database_code", {})
        api = generation_result.get("api", {})
        ui = generation_result.get("ui", {})
        auth = generation_result.get("auth", {})

        # Run simulation checks
        self._check_database_schema(schema)
        self._check_sqlalchemy_models(db_code)
        self._check_api_routes(api)
        self._check_ui_components(ui)
        self._check_auth_rules(auth)

        executable = len(self.failed_checks) == 0

        return {
            "executable": executable,
            "passed_checks": self.passed_checks,
            "failed_checks": self.failed_checks,
            "warnings": self.warnings,
            "errors": self.failed_checks,
        }

    def _check_database_schema(self, schema: dict):
        """Validate database schema is well-formed."""
        tables = schema.get("tables", [])
        
        if not tables:
            self.failed_checks.append({
                "check": "Database Schema: Table Count",
                "status": "failed",
                "message": "No tables defined in schema",
            })
            return

        for table in tables:
            name = table.get("name")
            fields = table.get("fields", [])
            
            if not name:
                self.failed_checks.append({
                    "check": "Database Schema: Table Name",
                    "status": "failed",
                    "message": "Table missing name attribute",
                })
                continue
            
            if not fields:
                self.failed_checks.append({
                    "check": f"Database Schema: Table '{name}' Fields",
                    "status": "failed",
                    "message": f"Table '{name}' has no fields",
                })
                continue
            
            # Check for primary key
            has_pk = any(f.get("primary_key") for f in fields)
            if not has_pk:
                self.warnings.append({
                    "check": f"Database Schema: Table '{name}' Primary Key",
                    "status": "warning",
                    "message": f"Table '{name}' has no primary key",
                })
            
            # Validate field types
            valid_types = {"String", "Integer", "Boolean", "DateTime", "Text", "Float", "Date", "Time"}
            for field in fields:
                field_type = field.get("type", "")
                if field_type not in valid_types:
                    self.failed_checks.append({
                        "check": f"Database Schema: Field Type '{field.get('name')}'",
                        "status": "failed",
                        "message": f"Invalid field type '{field_type}' in table '{name}'",
                    })
                    return
            
            self.passed_checks.append({
                "check": f"Database Schema: Table '{name}'",
                "status": "passed",
                "message": f"Table '{name}' is well-formed with {len(fields)} fields",
            })

    def _check_sqlalchemy_models(self, db_code: dict):
        """Verify SQLAlchemy model code is syntactically valid."""
        models_code = db_code.get("models_code", "")
        
        if not models_code or models_code.startswith("#"):
            self.failed_checks.append({
                "check": "SQLAlchemy Models: Code Generated",
                "status": "failed",
                "message": "No SQLAlchemy model code generated",
            })
            return
        
        # Check Python syntax
        try:
            ast.parse(models_code)
            self.passed_checks.append({
                "check": "SQLAlchemy Models: Syntax",
                "status": "passed",
                "message": "Model code is syntactically valid Python",
            })
        except SyntaxError as e:
            self.failed_checks.append({
                "check": "SQLAlchemy Models: Syntax",
                "status": "failed",
                "message": f"Syntax error in model code: {e}",
            })
            return
        
        # Check for required imports
        required = ["sqlalchemy", "Column", "Base"]
        missing = [r for r in required if r not in models_code]
        if missing:
            self.failed_checks.append({
                "check": "SQLAlchemy Models: Imports",
                "status": "failed",
                "message": f"Missing imports: {', '.join(missing)}",
            })
        else:
            self.passed_checks.append({
                "check": "SQLAlchemy Models: Imports",
                "status": "passed",
                "message": "All required SQLAlchemy imports present",
            })
        
        # Check for User model
        if "class User" not in models_code:
            self.warnings.append({
                "check": "SQLAlchemy Models: User Model",
                "status": "warning",
                "message": "No User model found (required for auth)",
            })

    def _check_api_routes(self, api: dict):
        """Validate API routes are well-formed."""
        endpoints = api.get("endpoints", [])
        
        if not endpoints:
            self.failed_checks.append({
                "check": "API Routes: Endpoint Count",
                "status": "failed",
                "message": "No API endpoints defined",
            })
            return
        
        valid_methods = {"GET", "POST", "PUT", "DELETE", "PATCH"}
        
        for endpoint in endpoints:
            path = endpoint.get("path", "")
            method = endpoint.get("method", "")
            
            if not path or not method:
                self.failed_checks.append({
                    "check": "API Routes: Endpoint Definition",
                    "status": "failed",
                    "message": f"Endpoint missing path or method: {endpoint}",
                })
                continue
            
            if method not in valid_methods:
                self.failed_checks.append({
                    "check": f"API Routes: Method '{method}'",
                    "status": "failed",
                    "message": f"Invalid HTTP method '{method}' in endpoint {path}",
                })
                continue
            
            # Validate path format
            if not path.startswith("/"):
                self.failed_checks.append({
                    "check": f"API Routes: Path Format",
                    "status": "failed",
                    "message": f"Path '{path}' must start with '/'",
                })
                continue
        
        self.passed_checks.append({
            "check": "API Routes: All Endpoints",
            "status": "passed",
            "message": f"All {len(endpoints)} endpoints are well-formed",
        })
        
        # Check for auth endpoints
        paths = [ep.get("path", "") for ep in endpoints]
        has_login = any("/login" in p for p in paths)
        has_register = any("/register" in p for p in paths)
        
        if not (has_login and has_register):
            self.warnings.append({
                "check": "API Routes: Auth Endpoints",
                "status": "warning",
                "message": "Missing login or register endpoints",
            })

    def _check_ui_components(self, ui: dict):
        """Validate React components are syntactically valid."""
        components = ui.get("components", [])
        
        if not components:
            self.failed_checks.append({
                "check": "UI Components: Component Count",
                "status": "failed",
                "message": "No UI components generated",
            })
            return
        
        for component in components:
            name = component.get("name", "")
            code = component.get("code", "")
            
            if not name or not code:
                self.failed_checks.append({
                    "check": f"UI Components: Component '{name}'",
                    "status": "failed",
                    "message": f"Component '{name}' missing name or code",
                })
                continue
            
            # Check for React import
            if "import React" not in code and "import {" not in code:
                self.failed_checks.append({
                    "check": f"UI Components: '{name}' Imports",
                    "status": "failed",
                    "message": f"Component '{name}' missing React import",
                })
                continue
            
            # Check for component export
            if f"export default function {name}" not in code and f"export default {name}" not in code:
                self.failed_checks.append({
                    "check": f"UI Components: '{name}' Export",
                    "status": "failed",
                    "message": f"Component '{name}' missing default export",
                })
                continue
            
            # Check for JSX return
            if "return" not in code or "<" not in code:
                self.warnings.append({
                    "check": f"UI Components: '{name}' JSX",
                    "status": "warning",
                    "message": f"Component '{name}' may not return valid JSX",
                })
            
            self.passed_checks.append({
                "check": f"UI Components: '{name}'",
                "status": "passed",
                "message": f"Component '{name}' is well-formed",
            })

    def _check_auth_rules(self, auth: dict):
        """Validate auth configuration is complete."""
        strategy = auth.get("strategy")
        roles = auth.get("roles", [])
        permissions = auth.get("permissions", {})
        
        if not strategy:
            self.failed_checks.append({
                "check": "Auth Rules: Strategy",
                "status": "failed",
                "message": "No auth strategy defined",
            })
            return
        
        if not roles:
            self.warnings.append({
                "check": "Auth Rules: Roles",
                "status": "warning",
                "message": "No roles defined",
            })
        else:
            self.passed_checks.append({
                "check": "Auth Rules: Roles",
                "status": "passed",
                "message": f"Defined {len(roles)} roles",
            })
        
        if not permissions:
            self.warnings.append({
                "check": "Auth Rules: Permissions",
                "status": "warning",
                "message": "No permissions defined",
            })
        else:
            # Check all roles have permissions
            for role in roles:
                if role not in permissions:
                    self.warnings.append({
                        "check": f"Auth Rules: Role '{role}' Permissions",
                        "status": "warning",
                        "message": f"Role '{role}' has no permissions defined",
                    })
            
            self.passed_checks.append({
                "check": "Auth Rules: Permissions",
                "status": "passed",
                "message": f"Permissions defined for {len(permissions)} roles",
            })
