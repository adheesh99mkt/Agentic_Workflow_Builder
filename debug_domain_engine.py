#!/usr/bin/env python3
"""
Debug domain expert engine execution
"""
import asyncio
import json
from backend.agents.domain_expert_agent import DomainExpertEngine
from backend.agents.base import AgentContext, AgentWorkflow

async def test_domain_engine_directly():
    print("🧪 Testing Domain Expert Engine Directly")
    print("=" * 45)
    
    # Create a proper AgentWorkflow object
    workflow = AgentWorkflow(
        intent={
            "objective": "Execute Data Analysis Agent template",
            "description": "Analyzes structured data and generates summaries, trends, and insights"
        },
        sql_query="SELECT 1",
        validation_steps=["schema_validation", "safety_check"],
        explanation="Template-based agent for Data Analysis Agent",
        preview_data=None,
        metadata={}
    )
    
    # Create context
    context = AgentContext(
        workspace_id="test-workspace",
        user_id="test-user",
        user_input="Test execution",
        schema_metadata={},  # Empty for testing
        db_config={}  # Empty for testing
    )
    
    # Create domain expert engine
    engine = DomainExpertEngine()
    print(f"✅ Created domain expert engine (version: {engine.version})")
    
    try:
        print("🔧 Executing agent...")
        result = await engine.execute_agent(workflow, context)
        print(f"✅ Execution result: {'SUCCESS' if result.success else 'FAILED'}")
        if result.success:
            print(f"   Data: {result.data}")
        else:
            print(f"   Error: {result.error}")
    except Exception as e:
        print(f"❌ Execution failed with exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_domain_engine_directly())