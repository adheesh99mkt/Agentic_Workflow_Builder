"""
Agent Template Service
---------------------
Enhanced service for creating agents from templates with proper SQL generation
and fallback mechanisms to handle edge cases.
"""

import asyncio
import logging
import uuid
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models import Agent, AgentStatus, Workspace, User
from backend.agents.base import agent_registry, AgentContext
from backend.services.studio.enhanced_icap_mcp_client import enhanced_icap_mcp_client
from backend.utils.db_helpers import get_decrypted_db_config

logger = logging.getLogger(__name__)


class AgentTemplateService:
    """Service for creating agents from templates with robust SQL generation"""
    
    async def create_agent_from_template(
        self,
        db: AsyncSession,
        workspace_id: str,
        user_id: str,
        template_data: Dict[str, Any],
        agent_name: str,
        initial_message: Optional[str] = None
    ) -> Agent:
        """
        Create an agent from template with proper SQL generation
        
        Args:
            db: Database session
            workspace_id: Workspace UUID string
            user_id: User UUID string  
            template_data: Template definition from JSON
            agent_name: Name for the new agent
            initial_message: Optional custom message to override template description
            
        Returns:
            Created Agent instance
        """
        # Get workspace and user
        workspace_result = await db.execute(
            select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
        )
        workspace = workspace_result.scalar_one_or_none()
        
        if not workspace:
            raise ValueError(f"Workspace {workspace_id} not found")
            
        user_result = await db.execute(
            select(User).where(User.id == uuid.UUID(user_id))
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        # Prepare user input for SQL generation
        user_input = initial_message or template_data.get("description") or template_data["name"]
        engine_type = template_data.get("engine_type", "report")
        
        # Build agent context
        context = AgentContext(
            workspace_id=workspace_id,
            user_id=user_id,
            user_input=user_input,
            schema_metadata=workspace.schema_metadata or {},
            db_config=workspace.db_config or {},
        )
        
        # Try to generate proper workflow using AI pipeline
        workflow_definition = await self._generate_workflow_with_fallback(
            engine_type=engine_type,
            context=context,
            template_data=template_data,
            user_input=user_input
        )
        
        # Create agent
        agent = Agent(
            workspace_id=workspace.id,
            name=agent_name,
            description=template_data.get("description", ""),
            engine_type=engine_type,
            workflow_definition=workflow_definition,
            created_by=user.id,
            status=AgentStatus.active,
        )
        
        db.add(agent)
        await db.flush()
        await db.refresh(agent)
        
        logger.info(f"Created agent {agent.id} from template {template_data['id']}")
        return agent
    
    async def _generate_workflow_with_fallback(
        self,
        engine_type: str,
        context: AgentContext,
        template_data: Dict[str, Any],
        user_input: str
    ) -> Dict[str, Any]:
        """
        Generate workflow with multiple fallback strategies:
        1. AI pipeline via icap-mcp
        2. LLM-based generation
        3. Template-based SQL with validation
        4. Minimal placeholder with clear instructions
        """
        # Strategy 1: Try AI pipeline with icap-mcp (with timeout)
        try:
            engine_instance = agent_registry.create_instance(engine_type)
            if engine_instance is None:
                raise ValueError(f"Engine type '{engine_type}' not registered")
                
            # Add timeout to prevent hanging
            ai_workflow = await asyncio.wait_for(engine_instance.create_agent(context), timeout=15.0)
            workflow_definition = ai_workflow.dict()
            
            # Add template metadata
            workflow_definition.setdefault("metadata", {})
            workflow_definition["metadata"].update({
                "template_id": template_data["id"],
                "template_name": template_data["name"],
                "category": template_data.get("category", "general"),
                "source": "ai_pipeline"
            })
            
            logger.info(f"AI pipeline successfully generated workflow for template {template_data['id']}")
            return workflow_definition
            
        except asyncio.TimeoutError:
            logger.warning(f"AI pipeline timed out for template {template_data['id']}")
        except Exception as e:
            logger.warning(f"AI pipeline failed for template {template_data['id']}: {e}")
            
        # Strategy 2: Try icap-mcp direct SQL generation
        try:
            # Filter relevant schema for the intent
            filtered_schema = self._filter_relevant_tables(user_input, context.schema_metadata)
            logger.info(f"Filtered schema for intent '{user_input}': {len(filtered_schema.get('views', {}))} views available")
            
            # Get template SQL to use as fallback if icap-mcp fails
            template_workflow = template_data.get("workflow_template", {})
            template_sql = template_workflow.get("sql_template", "")
            
            # Check if views are actually available
            available_views = filtered_schema.get("views", {})
            if not available_views:
                logger.warning(f"No views available for intent '{user_input}'. Available views in context: {len(context.schema_metadata.get('views', {})) if context.schema_metadata else 0}")
            
            # Add timeout to prevent hanging
            sql_query = await asyncio.wait_for(
                enhanced_icap_mcp_client.generate_sql_with_fallback(
                    query=user_input,
                    tenant_id=context.workspace_id,
                    views=available_views,
                    fallback_sql=template_sql  # Use template SQL as fallback
                ),
                timeout=15.0
            )
            
            # Check if the returned SQL is still a placeholder
            if sql_query and ("SELECT 1" in sql_query or "No schema available" in sql_query):
                logger.warning(f"icap-mcp returned placeholder SQL despite having views: {sql_query}")
                raise Exception("icap-mcp returned placeholder SQL")
            
            workflow_definition = {
                "intent": {
                    "objective": f"Execute {template_data['name']} template",
                    "description": template_data.get("description", ""),
                    "original_request": user_input,
                },
                "sql_query": sql_query,
                "validation_steps": [
                    {"step": "schema_validation", "description": "Validate schema compatibility"},
                    {"step": "safety_check", "description": "Perform safety checks"},
                ],
                "explanation": f"Generated from template: {template_data['name']}",
                "preview_data": None,
                "metadata": {
                    "template_id": template_data["id"],
                    "template_name": template_data["name"],
                    "category": template_data.get("category", "general"),
                    "source": "icap_mcp_direct"
                }
            }
            
            logger.info(f"icap-mcp direct SQL generation successful for template {template_data['id']}")
            return workflow_definition
            
        except asyncio.TimeoutError:
            logger.warning(f"icap-mcp direct generation timed out for template {template_data['id']}")
        except Exception as e:
            logger.warning(f"icap-mcp direct generation failed: {e}")
            # Log more details about the context
            logger.info(f"Context schema metadata has views: {bool(context.schema_metadata and context.schema_metadata.get('views'))}")
            if context.schema_metadata and context.schema_metadata.get('views'):
                logger.info(f"Number of views in context: {len(context.schema_metadata['views'])}")
            
        # Strategy 3: Use template SQL with validation
        template_workflow = template_data.get("workflow_template", {})
        template_sql = template_workflow.get("sql_template")
        
        logger.info(f"Template workflow: {template_workflow}")
        logger.info(f"Template SQL: {template_sql}")
        
        if template_sql and self._validate_template_sql(template_sql, context.schema_metadata):
            workflow_definition = {
                "intent": {
                    "objective": f"Execute {template_data['name']} template",
                    "description": template_data.get("description", ""),
                    "original_request": user_input,
                },
                "sql_query": template_sql,
                "validation_steps": [
                    {"step": "schema_validation", "description": "Validate schema compatibility"},
                    {"step": "safety_check", "description": "Perform safety checks"},
                ],
                "explanation": f"Template-based SQL from {template_data['name']}",
                "preview_data": None,
                "metadata": {
                    "template_id": template_data["id"],
                    "template_name": template_data["name"],
                    "category": template_data.get("category", "general"),
                    "source": "template_sql",
                    "needs_validation": True
                }
            }
            
            logger.info(f"Using template SQL for {template_data['id']}")
            return workflow_definition
        else:
            logger.warning(f"Template SQL validation failed for {template_data['id']}. Template SQL: {template_sql}, Schema metadata has views: {'views' in context.schema_metadata if context.schema_metadata else 'False'}")
            
            # If template doesn't have SQL but has schema requirements, try to generate SQL based on description
            if not template_sql and context.schema_metadata and context.schema_metadata.get("views"):
                logger.info(f"No SQL template found, attempting to generate SQL for template {template_data['id']} based on description")
                # Proceed to Strategy 2 (icap-mcp) to generate SQL from the user intent and available schema
                # This is handled by skipping to the next strategy
        
        # Strategy 4: Build a user-friendly SQL from schema metadata
        if context.schema_metadata and context.schema_metadata.get("views"):
            intent_lower = user_input.lower()
            views = context.schema_metadata["views"]

            # Prefer views whose name overlaps with intent keywords
            matching_views = [
                v for v in views.keys()
                if any(kw in v.lower() for kw in intent_lower.split())
            ]
            if not matching_views:
                matching_views = [next(iter(views))]

            first_matching_view = matching_views[0]
            # Use the rewriter so we get explicit columns, not SELECT *
            fallback_sql = enhanced_icap_mcp_client._generate_user_friendly_sql(
                user_input, {first_matching_view: views[first_matching_view]}
            )
        else:
            fallback_sql = "SELECT 1 -- No schema available, please connect database"
        
        workflow_definition = {
            "intent": {
                "objective": f"Execute {template_data['name']} template",
                "description": template_data.get("description", ""),
                "original_request": user_input,
            },
            "sql_query": fallback_sql,
            "validation_steps": [
                {"step": "schema_validation", "description": "Validate schema compatibility"},
                {"step": "safety_check", "description": "Perform safety checks"},
            ],
            "explanation": f"Template-based agent for {template_data['name']}. Schema available, using basic query.",
            "preview_data": None,
            "metadata": {
                "template_id": template_data["id"],
                "template_name": template_data["name"],
                "category": template_data.get("category", "general"),
                "source": "schema_fallback" if context.schema_metadata and context.schema_metadata.get("views") else "placeholder",
                "needs_configuration": True if not (context.schema_metadata and context.schema_metadata.get("views")) else False
            }
        }
        
        logger.info(f"Created placeholder workflow for {template_data['id']} - requires configuration")
        return workflow_definition
    
    def _filter_relevant_tables(self, intent: str, schema_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Filter schema to only relevant VIEWS based on intent - VIEWS ONLY (NOT TABLES)"""
        if not schema_metadata or "views" not in schema_metadata:
            return {"views": {}}
            
        # Simple keyword matching for now - can be enhanced with NLP
        relevant_views = {}
        intent_lower = intent.lower()
        
        for view_name, view_info in schema_metadata["views"].items():
            # Check if view name or any column name matches intent keywords
            view_relevant = (
                view_name.lower() in intent_lower or
                any(col_name.lower() in intent_lower for col_name in view_info.get("columns", {}))
            )
            
            if view_relevant:
                relevant_views[view_name] = view_info
        
        # If no relevant views found but views exist, return all views
        # This ensures icap-mcp has schema to work with even if specific intent doesn't match
        if not relevant_views and schema_metadata.get("views"):
            logger.info(f"No specific views matched intent '{intent}', returning all available views for SQL generation")
            return {"views": schema_metadata["views"]}
                
        return {"views": relevant_views}
    
    def _validate_template_sql(self, sql: str, schema_metadata: Dict[str, Any]) -> bool:
        """Basic validation of template SQL against schema - VIEWS ONLY (NOT TABLES)"""
        if not sql or not schema_metadata or "views" not in schema_metadata:
            return False
            
        # Check if SQL contains view references that exist in schema
        sql_lower = sql.lower()
        views = schema_metadata["views"]
        
        # Simple check - at least one view from schema should be referenced
        view_references = [view_name.lower() for view_name in views.keys() 
                           if view_name.lower() in sql_lower]
        
        return len(view_references) > 0


# Singleton instance
agent_template_service = AgentTemplateService()