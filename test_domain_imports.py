#!/usr/bin/env python3
"""
Test domain expert agent imports
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("1️⃣ Testing base imports...")
    from backend.agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
    print("✅ Base imports successful")
    
    print("2️⃣ Testing domain expert agent import...")
    from backend.agents.domain_expert_agent import DomainExpertEngine
    print("✅ Domain expert agent import successful")
    
    print("3️⃣ Testing agent creation...")
    engine = DomainExpertEngine()
    print(f"✅ Domain expert engine created (version: {engine.version})")
    
    print("4️⃣ Testing workflow creation...")
    workflow = AgentWorkflow(
        intent={"objective": "test"},
        sql_query="SELECT 1",
        validation_steps=[],
        explanation="test"
    )
    print("✅ Workflow creation successful")
    
    print("✅ All tests passed!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()