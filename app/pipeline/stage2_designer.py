"""
Stage 2: System Design Blueprint

Takes the extracted intent and designs the logical blueprint of the application:
- Pages/views
- API endpoint groups
- Database table structure
- Business rules
- Role-based permission matrix

Uses Claude 3.5 Sonnet for architectural reasoning.
"""

import json
import logging
from typing import Optional

from app.core import get_llm_client, get_settings
from app.schemas.stage1_intent import IntentExtraction
from app.schemas.stage2_design import (
    SystemDesignBlueprint,
    PageDefinition,
    APIEndpoint,
    APIEndpointGroup,
    DatabaseTable,
    BusinessRule,
    RolePermissionMatrix,
    PageType,
    HTTPMethod,
)

logger = logging.getLogger(__name__)


class SystemDesigner:
    """
    Stage 2 of the compilation pipeline.
    
    Designs the logical blueprint of the application based on extracted intent.
    """
    
    def __init__(self):
        self.llm_client = get_llm_client()
        self.settings = get_settings()
    
    def design_system(self, intent: IntentExtraction) -> SystemDesignBlueprint:
        """
        Design the system blueprint based on extracted intent.
        
        Args:
            intent: IntentExtraction from Stage 1
            
        Returns:
            SystemDesignBlueprint with full architectural details
        """
        logger.info("Starting Stage 2: System Design")
        
        # Step 1: Architectural reasoning
        architecture_reasoning = self._reason_about_architecture(intent)
        
        # Step 2: Structured design extraction
        design_data = self._extract_design_structure(intent, architecture_reasoning)
        
        # Step 3: Build the blueprint object
        blueprint = self._build_blueprint_object(intent, design_data, architecture_reasoning)
        
        logger.info(f"Stage 2 completed: Designed {len(blueprint.pages)} pages, "
                   f"{len(blueprint.api_groups)} API groups, {len(blueprint.core_tables)} tables")
        
        return blueprint
    
    def _reason_about_architecture(self, intent: IntentExtraction) -> str:
        """
        Use Sonnet to reason about the system architecture.
        """
        entities_desc = "\n".join([
            f"- {e.name}: {e.description or 'N/A'}"
            for e in intent.core_entities
        ])
        
        features_desc = "\n".join([
            f"- {f.name} ({f.type}): {f.description}"
            for f in intent.features
        ])
        
        system_prompt = """You are an expert software architect designing scalable, maintainable systems.

Given an application intent, design the logical blueprint including:
1. Key pages/views and their relationships
2. API endpoint groups and operations
3. Core database tables and relationships
4. Business rules and constraints
5. Role-based access control
6. System characteristics (multi-tenant, real-time, etc.)

Ensure the design is coherent, follows best practices, and all entities are properly represented."""
        
        design_prompt = f"""Design a system blueprint for:

APPLICATION: {intent.application_name}
DESCRIPTION: {intent.application_description}

CORE ENTITIES:
{entities_desc}

KEY FEATURES:
{features_desc}

IDENTIFIED ROLES:
{', '.join(intent.identified_roles) if intent.identified_roles else 'None specified'}

COMPLEXITY: {intent.estimated_complexity}
INTEGRATIONS: {', '.join(intent.external_integrations) if intent.external_integrations else 'None'}

AMBIGUITIES/ASSUMPTIONS:
{chr(10).join(f"- {a.suggested_assumption}" for a in intent.ambiguities) if intent.ambiguities else 'None'}

Design a complete system blueprint with pages, APIs, database schema, and permissions."""
        
        reasoning = self.llm_client.call_sonnet_reasoning(
            system_prompt=system_prompt,
            user_message=design_prompt,
            max_tokens=self.settings.MAX_TOKENS_STAGE2,
        )
        
        return reasoning
    
    def _extract_design_structure(self, intent: IntentExtraction, reasoning: str) -> dict:
        """
        Extract structured design using Haiku.
        """
        system_prompt = """You are a software architecture expert extracting design specifications.

Extract the following from the architectural reasoning:

1. pages: List of pages/views with:
   - id, name, page_type (dashboard/list/detail/form/modal/report/settings/admin/login/landing/other)
   - description, required_roles, related_api_endpoints, core_entities, features, child_pages

2. api_groups: List of API endpoint groups with:
   - id, name, resource_name, base_path
   - endpoints: List with (id, path, method (GET/POST/PUT/PATCH/DELETE), description, required_roles, request_entity, response_entity)

3. core_tables: List of database tables with:
   - name, description, primary_key, columns, foreign_keys, indexes, unique_constraints

4. business_rules: List with:
   - id, description, affected_entities, validation_logic, error_message

5. roles: List of role permission matrices with:
   - role_name, description, permissions (resource_id -> [actions]), page_access, api_access

6. system_characteristics:
   - is_multi_tenant, is_real_time, requires_notifications, requires_payments

Return ONLY valid JSON with all fields. No markdown."""
        
        design_prompt = f"""Extract the complete design specification from this architectural blueprint:

INTENT SUMMARY:
- Application: {intent.application_name}
- Entities: {', '.join(e.name for e in intent.core_entities)}
- Roles: {', '.join(intent.identified_roles)}

ARCHITECTURAL REASONING:
{reasoning}

Extract a complete design specification as valid JSON."""
        
        response = self.llm_client.call_haiku_structured(
            system_prompt=system_prompt,
            user_message=design_prompt,
            max_tokens=self.settings.MAX_TOKENS_STAGE2,
        )
        
        try:
            cleaned = response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("```")[1]
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:]
            
            design_data = json.loads(cleaned)
            return design_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse design JSON: {str(e)}")
            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")
    
    def _build_blueprint_object(
        self,
        intent: IntentExtraction,
        design_data: dict,
        reasoning: str
    ) -> SystemDesignBlueprint:
        """
        Build and validate the SystemDesignBlueprint object.
        """
        
        # Build pages
        pages = []
        for page_data in design_data.get("pages", []):
            page_type = page_data.get("page_type", "other")
            try:
                page_type_enum = PageType(page_type.lower())
            except ValueError:
                page_type_enum = PageType.OTHER
            
            page = PageDefinition(
                id=page_data.get("id", f"page_{len(pages)}"),
                name=page_data.get("name", "Unnamed Page"),
                page_type=page_type_enum,
                description=page_data.get("description", ""),
                required_roles=page_data.get("required_roles", []),
                related_api_endpoints=page_data.get("related_api_endpoints", []),
                core_entities=page_data.get("core_entities", []),
                features=page_data.get("features", []),
                child_pages=page_data.get("child_pages", [])
            )
            pages.append(page)
        
        # Build API groups
        api_groups = []
        for group_data in design_data.get("api_groups", []):
            endpoints = []
            for ep_data in group_data.get("endpoints", []):
                try:
                    method = HTTPMethod(ep_data.get("method", "GET").upper())
                except ValueError:
                    method = HTTPMethod.GET
                
                endpoint = APIEndpoint(
                    id=ep_data.get("id", f"endpoint_{len(endpoints)}"),
                    path=ep_data.get("path", "/"),
                    method=method,
                    description=ep_data.get("description", ""),
                    required_roles=ep_data.get("required_roles", []),
                    request_entity=ep_data.get("request_entity"),
                    response_entity=ep_data.get("response_entity"),
                    query_params=ep_data.get("query_params", []),
                    authentication_required=ep_data.get("authentication_required", True)
                )
                endpoints.append(endpoint)
            
            group = APIEndpointGroup(
                id=group_data.get("id", f"api_group_{len(api_groups)}"),
                name=group_data.get("name", "API Group"),
                description=group_data.get("description", ""),
                resource_name=group_data.get("resource_name", "Resource"),
                endpoints=endpoints,
                base_path=group_data.get("base_path", "/api")
            )
            api_groups.append(group)
        
        # Build database tables
        tables = []
        for table_data in design_data.get("core_tables", []):
            table = DatabaseTable(
                name=table_data.get("name", f"table_{len(tables)}"),
                description=table_data.get("description", ""),
                primary_key=table_data.get("primary_key", "id"),
                columns=table_data.get("columns", []),
                foreign_keys=table_data.get("foreign_keys", {}),
                indexes=table_data.get("indexes", []),
                unique_constraints=table_data.get("unique_constraints", [])
            )
            tables.append(table)
        
        # Build business rules
        rules = []
        for rule_data in design_data.get("business_rules", []):
            rule = BusinessRule(
                id=rule_data.get("id", f"rule_{len(rules)}"),
                description=rule_data.get("description", ""),
                affected_entities=rule_data.get("affected_entities", []),
                validation_logic=rule_data.get("validation_logic", ""),
                error_message=rule_data.get("error_message")
            )
            rules.append(rule)
        
        # Build roles
        roles = []
        for role_data in design_data.get("roles", []):
            role = RolePermissionMatrix(
                role_name=role_data.get("role_name", "user"),
                description=role_data.get("description", ""),
                permissions=role_data.get("permissions", {}),
                page_access=role_data.get("page_access", []),
                api_access=role_data.get("api_access", [])
            )
            roles.append(role)
        
        # Get system characteristics
        characteristics = design_data.get("system_characteristics", {})
        
        # Build the blueprint
        blueprint = SystemDesignBlueprint(
            blueprint_id=f"bp_{intent.prompt_hash[:8]}",
            application_name=intent.application_name,
            design_version="1.0",
            pages=pages,
            api_groups=api_groups,
            core_tables=tables,
            business_rules=rules,
            roles=roles,
            is_multi_tenant=characteristics.get("is_multi_tenant", False),
            is_real_time=characteristics.get("is_real_time", False),
            requires_notifications=characteristics.get("requires_notifications", False),
            requires_payments=characteristics.get("requires_payments", False),
            external_integrations=intent.external_integrations,
            architecture_notes=reasoning[:500],  # Summary of reasoning
            security_considerations=design_data.get("security_considerations", []),
            data_privacy_notes=design_data.get("data_privacy_notes", []),
            is_validated=False
        )
        
        return blueprint


def create_system_designer() -> SystemDesigner:
    """Factory function to create a SystemDesigner instance."""
    return SystemDesigner()
