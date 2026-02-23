#!/usr/bin/env python3
"""
Test agent registry and engine creation
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("1️⃣ Testing agent registry import...")
    from backend.agents.base import agent_registry
    print("✅ Agent registry imported successfully")
    
    print("2️⃣ Testing domain engine creation...")
    engine = agent_registry.create_instance("domain")
    if engine:
        print(f"✅ Domain engine created: {engine.__class__.__name__}")
        print(f"   Engine type: {engine.engine_type}")
        print(f"   Version: {engine.version}")
    else:
        print("❌ Failed to create domain engine")
        
    print("3️⃣ Testing available engines...")
    engines = agent_registry.list_engines()
    print(f"✅ Available engines: {engines}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()