"""
RepairEngine: Targeted repair of validation failures without full regeneration.
Patches specific layers (API, Database, Auth, UI) based on validation errors.
"""
import json
from typing import Dict, List, Any
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


class RepairEngine:
    def __init__(self):
        self.issues_detected = 0
        self.issues_repaired = 0
        self.repair_actions = []
        self.remaining_failures = []

    def repair(self, generation_result: dict, validation_report: dict) -> dict:
        """
        Repair validation failures by patching affected layers.
        Returns RepairReport with actions taken.
        """
        self.issues_detected = len(validation_report.get("errors", []))
        self.issues_repaired = 0
        self.repair_actions = []
        self.remaining_failures = []

        if self.issues_detected == 0:
            return {
                "issues_detected": 0,
                "issues_repaired": 0,
                "repair_actions": [],
                "remaining_failures": [],
                "repaired_artifacts": {},
            }

        errors = validation_report.get("errors", [])
        repaired_artifacts = {}

        # Group errors by target layer
        errors_by_layer = {}
        for error in errors:
            target = error.get("target", "unknown")
            if target not in errors_by_layer:
                errors_by_layer[target] = []
            errors_by_layer[target].append(error)

        # Repair each layer
        if "Database" in errors_by_layer:
            repaired_schema = self._repair_database_layer(
                generation_result.get("schema", {}),
                generation_result.get("architecture", {}),
                errors_by_layer["Database"]
            )
            if repaired_schema:
                repaired_artifacts["schema"] = repaired_schema

        if "API" in errors_by_layer:
            repaired_api = self._repair_api_layer(
                generation_result.get("api", {}),
                generation_result.get("schema", {}),
                errors_by_layer["API"]
            )
            if repaired_api:
                repaired_artifacts["api"] = repaired_api

        if "Auth" in errors_by_layer:
            repaired_auth = self._repair_auth_layer(
                generation_result.get("auth", {}),
                generation_result.get("api", {}),
                errors_by_layer["Auth"]
            )
            if repaired_auth:
                repaired_artifacts["auth"] = repaired_auth

        if "UI" in errors_by_layer:
            repaired_ui = self._repair_ui_layer(
                generation_result.get("ui", {}),
                generation_result.get("api", {}),
                errors_by_layer["UI"]
            )
            if repaired_ui:
                repaired_artifacts["ui"] = repaired_ui

        return {
            "issues_detected": self.issues_detected,
            "issues_repaired": self.issues_repaired,
            "repair_actions": self.repair_actions,
            "remaining_failures": self.remaining_failures,
            "repaired_artifacts": repaired_artifacts,
        }

    def _repair_database_layer(self, schema: dict, architecture: dict, errors: list) -> dict:
        """Patch database schema to fix validation errors."""
        missing_tables = []
        missing_fields = []
        broken_fks = []

        for error in errors:
            msg = error.get("message", "")
            if "doesn't exist in database schema" in msg or "has no corresponding database table" in msg:
                # Extract entity name
                import re
                match = re.search(r"entity '(\w+)'|Entity '(\w+)'", msg)
                if match:
                    entity = match.group(1) or match.group(2)
                    missing_tables.append(entity)
            elif "doesn't exist in table" in msg:
                match = re.search(r"field '(\w+)'.*table '(\w+)'", msg)
                if match:
                    missing_fields.append((match.group(2), match.group(1)))
            elif "references non-existent table" in msg:
                match = re.search(r"references non-existent table '(\w+)'", msg)
                if match:
                    broken_fks.append(match.group(1))

        if not (missing_tables or missing_fields or broken_fks):
            return None

        # Use LLM to generate missing tables
        prompt = f"""
You are a database architect. Given the current schema and errors, generate ONLY the missing or corrected parts.

Current schema:
{json.dumps(schema, indent=2)}

Architecture context:
{json.dumps(architecture, indent=2)}

Repair instructions:
- Add these missing tables: {missing_tables}
- Add these missing fields: {missing_fields}
- Fix broken foreign keys referencing: {broken_fks}

Return JSON in the SAME format as the current schema, but ONLY include NEW or CORRECTED tables.
Do NOT return the entire schema. Return ONLY what needs to be added or fixed.

Format:
{{
  "tables": [ /* only new/corrected tables */ ]
}}
"""

        def _call():
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            return json.loads(response.text)

        try:
            patch = call_with_retry(_call)
            # Merge patch into original schema
            existing_tables = {t["name"].lower(): t for t in schema.get("tables", [])}
            for new_table in patch.get("tables", []):
                existing_tables[new_table["name"].lower()] = new_table
            
            patched_schema = {"tables": list(existing_tables.values())}
            
            self.issues_repaired += len(missing_tables) + len(missing_fields) + len(broken_fks)
            self.repair_actions.append({
                "layer": "Database",
                "action": "Added missing tables and fields",
                "details": f"Added {len(missing_tables)} tables, {len(missing_fields)} fields",
            })
            return patched_schema
        except Exception as e:
            self.remaining_failures.append({
                "layer": "Database",
                "reason": str(e),
            })
            return None

    def _repair_api_layer(self, api: dict, schema: dict, errors: list) -> dict:
        """Patch API spec to fix validation errors."""
        # For now, remove endpoints that reference missing entities
        tables = {t["name"].lower() for t in schema.get("tables", [])}
        endpoints = api.get("endpoints", [])
        
        valid_endpoints = []
        removed = 0
        
        for endpoint in endpoints:
            path = endpoint.get("path", "")
            import re
            match = re.search(r"/api/(\w+)", path)
            if match:
                entity = match.group(1).lower().rstrip("s")
                if entity in tables or entity + "s" in tables:
                    valid_endpoints.append(endpoint)
                else:
                    removed += 1
            else:
                valid_endpoints.append(endpoint)
        
        if removed > 0:
            self.issues_repaired += removed
            self.repair_actions.append({
                "layer": "API",
                "action": "Removed invalid endpoints",
                "details": f"Removed {removed} endpoints referencing missing entities",
            })
            return {"endpoints": valid_endpoints}
        
        return None

    def _repair_auth_layer(self, auth: dict, api: dict, errors: list) -> dict:
        """Patch auth config to fix validation errors."""
        # Add missing roles
        missing_roles = set()
        for error in errors:
            msg = error.get("message", "")
            import re
            match = re.search(r"undefined role '(\w+)'", msg)
            if match:
                missing_roles.add(match.group(1))
        
        if missing_roles:
            patched_auth = dict(auth)
            existing_roles = set(patched_auth.get("roles", []))
            existing_roles.update(missing_roles)
            patched_auth["roles"] = list(existing_roles)
            
            # Add basic permissions for new roles
            permissions = patched_auth.get("permissions", {})
            for role in missing_roles:
                if role not in permissions:
                    permissions[role] = ["read"]
            patched_auth["permissions"] = permissions
            
            self.issues_repaired += len(missing_roles)
            self.repair_actions.append({
                "layer": "Auth",
                "action": "Added missing roles",
                "details": f"Added roles: {', '.join(missing_roles)}",
            })
            return patched_auth
        
        return None

    def _repair_ui_layer(self, ui: dict, api: dict, errors: list) -> dict:
        """Patch UI components to fix validation errors."""
        # Remove components that call non-existent APIs
        components = ui.get("components", [])
        valid_components = []
        removed = 0
        
        endpoints = {ep.get("path", "") for ep in api.get("endpoints", [])}
        
        for component in components:
            code = component.get("code", "")
            # Simple check: if component references broken API, skip it
            import re
            api_calls = re.findall(r'["\']/(api/[^"\']+)["\']', code)
            has_broken_call = False
            for api_path in api_calls:
                full_path = f"/{api_path}"
                if not any(ep.startswith(full_path) or full_path.startswith(ep) for ep in endpoints):
                    has_broken_call = True
                    break
            
            if not has_broken_call:
                valid_components.append(component)
            else:
                removed += 1
        
        if removed > 0:
            self.issues_repaired += removed
            self.repair_actions.append({
                "layer": "UI",
                "action": "Removed invalid components",
                "details": f"Removed {removed} components with broken API calls",
            })
            return {
                "components": valid_components,
                "app_router": ui.get("app_router", ""),
                "dependencies": ui.get("dependencies", []),
            }
        
        return None
