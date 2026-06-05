"""
ValidationEngine: Cross-layer consistency validation for generated artifacts.
Validates Database ↔ API, UI ↔ API, Auth ↔ API, Auth ↔ UI, Architecture ↔ Database.
"""
from typing import Dict, List, Any, Tuple
import re


class ValidationEngine:
    def __init__(self):
        self.checks_run = 0
        self.passed = 0
        self.failed = 0
        self.warnings = []
        self.errors = []

    def validate_all(self, generation_result: dict) -> dict:
        """Run all validation checks and return a ValidationReport."""
        self.checks_run = 0
        self.passed = 0
        self.failed = 0
        self.warnings = []
        self.errors = []

        architecture = generation_result.get("architecture", {})
        schema = generation_result.get("schema", {})
        api = generation_result.get("api", {})
        auth = generation_result.get("auth", {})
        ui = generation_result.get("ui", {})

        # Run all validation categories
        self._validate_database_api(schema, api)
        self._validate_ui_api(ui, api)
        self._validate_auth_api(auth, api)
        self._validate_auth_ui(auth, ui)
        self._validate_architecture_database(architecture, schema)

        return {
            "total_checks": self.checks_run,
            "passed": self.passed,
            "failed": self.failed,
            "warnings": self.warnings,
            "errors": self.errors,
            "valid": self.failed == 0,
        }

    # ── Database ↔ API ────────────────────────────────────────────────────────

    def _validate_database_api(self, schema: dict, api: dict):
        """Validate API endpoints reference valid database entities and fields."""
        tables = {t["name"].lower(): t for t in schema.get("tables", [])}
        endpoints = api.get("endpoints", [])

        for endpoint in endpoints:
            path = endpoint.get("path", "")
            self.checks_run += 1

            # Extract entity name from path (e.g., "/api/contacts" -> "contacts")
            match = re.search(r"/api/(\w+)", path)
            if not match:
                continue

            entity = match.group(1).lower()
            # Try singular form (contacts -> contact)
            entity_singular = entity.rstrip("s")

            if entity not in tables and entity_singular not in tables:
                self.failed += 1
                self.errors.append({
                    "category": "Database ↔ API",
                    "severity": "error",
                    "message": f"Endpoint {path} references entity '{entity}' which doesn't exist in database schema",
                    "source": "API",
                    "target": "Database",
                    "fix": f"Add table '{entity}' to database schema or update endpoint path",
                })
            else:
                self.passed += 1

            # Validate request/response fields exist in schema
            table_name = entity if entity in tables else entity_singular
            if table_name in tables:
                table_fields = {f["name"].lower() for f in tables[table_name].get("fields", [])}
                req_body = endpoint.get("request_body", {})
                for field in req_body.keys():
                    self.checks_run += 1
                    if field.lower() not in table_fields and field not in ["password", "token"]:
                        self.failed += 1
                        self.errors.append({
                            "category": "Database ↔ API",
                            "severity": "error",
                            "message": f"Request field '{field}' in {path} doesn't exist in table '{table_name}'",
                            "source": "API",
                            "target": "Database",
                            "fix": f"Add field '{field}' to table '{table_name}' or remove from API request",
                        })
                    else:
                        self.passed += 1

        # Validate foreign key references
        for table in schema.get("tables", []):
            for relation in table.get("relations", []):
                self.checks_run += 1
                ref = relation.get("references", "")  # e.g., "User.id"
                if "." in ref:
                    ref_table = ref.split(".")[0].lower()
                    if ref_table not in tables:
                        self.failed += 1
                        self.errors.append({
                            "category": "Database ↔ API",
                            "severity": "error",
                            "message": f"Foreign key in table '{table['name']}' references non-existent table '{ref_table}'",
                            "source": "Database",
                            "target": "Database",
                            "fix": f"Add table '{ref_table}' or fix foreign key reference",
                        })
                    else:
                        self.passed += 1

    # ── UI ↔ API ──────────────────────────────────────────────────────────────

    def _validate_ui_api(self, ui: dict, api: dict):
        """Validate UI components reference existing API endpoints."""
        endpoints = {ep.get("path", ""): ep for ep in api.get("endpoints", [])}
        components = ui.get("components", [])

        for component in components:
            code = component.get("code", "")
            self.checks_run += 1

            # Extract axios/fetch calls
            api_calls = re.findall(r'["\']/(api/[^"\']+)["\']', code)
            for api_path in api_calls:
                full_path = f"/{api_path}"
                # Match with or without trailing params
                base_path = re.sub(r'/\{[^}]+\}', '', full_path)
                matched = any(ep.startswith(base_path) or base_path.startswith(ep) for ep in endpoints.keys())
                
                if not matched:
                    self.failed += 1
                    self.errors.append({
                        "category": "UI ↔ API",
                        "severity": "error",
                        "message": f"Component '{component.get('name')}' calls non-existent API endpoint '{api_path}'",
                        "source": "UI",
                        "target": "API",
                        "fix": f"Add endpoint '{api_path}' to API or fix component API call",
                    })
                else:
                    self.passed += 1

    # ── Auth ↔ API ────────────────────────────────────────────────────────────

    def _validate_auth_api(self, auth: dict, api: dict):
        """Validate auth permissions map to existing routes and roles are valid."""
        endpoints = {ep.get("path", ""): ep for ep in api.get("endpoints", [])}
        protected_routes = auth.get("protected_routes", [])
        defined_roles = set(auth.get("roles", []))

        for route in protected_routes:
            self.checks_run += 1
            # Check if there's a matching API endpoint
            matched = any(route in ep or ep.startswith(route) for ep in endpoints.keys())
            if not matched:
                self.failed += 1
                self.warnings.append({
                    "category": "Auth ↔ API",
                    "severity": "warning",
                    "message": f"Protected route '{route}' has no matching API endpoint",
                    "source": "Auth",
                    "target": "API",
                    "fix": f"Add API endpoint for '{route}' or remove from protected routes",
                })
            else:
                self.passed += 1

        # Validate endpoint roles exist in auth config
        for endpoint in api.get("endpoints", []):
            roles = endpoint.get("roles", [])
            for role in roles:
                self.checks_run += 1
                if role not in defined_roles:
                    self.failed += 1
                    self.errors.append({
                        "category": "Auth ↔ API",
                        "severity": "error",
                        "message": f"Endpoint '{endpoint.get('path')}' requires undefined role '{role}'",
                        "source": "API",
                        "target": "Auth",
                        "fix": f"Add role '{role}' to auth config or remove from endpoint requirements",
                    })
                else:
                    self.passed += 1

    # ── Auth ↔ UI ─────────────────────────────────────────────────────────────

    def _validate_auth_ui(self, auth: dict, ui: dict):
        """Validate page access rules and protected pages require roles."""
        protected_routes = set(auth.get("protected_routes", []))
        public_routes = set(auth.get("public_routes", []))
        components = ui.get("components", [])

        for component in components:
            page_name = component.get("name", "").lower()
            self.checks_run += 1

            # Check if sensitive pages (admin, dashboard) are protected
            if any(keyword in page_name for keyword in ["admin", "dashboard", "settings"]):
                route = f"/{page_name.lower()}"
                if route not in protected_routes and route not in public_routes:
                    self.failed += 1
                    self.warnings.append({
                        "category": "Auth ↔ UI",
                        "severity": "warning",
                        "message": f"Sensitive page '{component.get('name')}' is not explicitly protected",
                        "source": "UI",
                        "target": "Auth",
                        "fix": f"Add '{route}' to protected_routes in auth config",
                    })
                else:
                    self.passed += 1
            else:
                self.passed += 1

    # ── Architecture ↔ Database ───────────────────────────────────────────────

    def _validate_architecture_database(self, architecture: dict, schema: dict):
        """Validate all entities from architecture exist in database schema."""
        entities = set(e.lower() for e in architecture.get("entities", []))
        tables = set(t["name"].lower() for t in schema.get("tables", []))

        for entity in entities:
            self.checks_run += 1
            # Check singular and plural forms
            if entity not in tables and entity + "s" not in tables and entity.rstrip("s") not in tables:
                self.failed += 1
                self.errors.append({
                    "category": "Architecture ↔ Database",
                    "severity": "error",
                    "message": f"Entity '{entity}' from architecture has no corresponding database table",
                    "source": "Architecture",
                    "target": "Database",
                    "fix": f"Add table '{entity}' to database schema",
                })
            else:
                self.passed += 1

        # Check reverse: all tables (except User) should map to entities
        for table_name in tables:
            if table_name in ["user", "users"]:
                continue
            self.checks_run += 1
            matched = any(
                table_name == ent or table_name == ent + "s" or table_name == ent.rstrip("s")
                for ent in entities
            )
            if not matched:
                self.failed += 1
                self.warnings.append({
                    "category": "Architecture ↔ Database",
                    "severity": "warning",
                    "message": f"Database table '{table_name}' has no corresponding entity in architecture",
                    "source": "Database",
                    "target": "Architecture",
                    "fix": f"Add entity '{table_name}' to architecture or remove table",
                })
            else:
                self.passed += 1
