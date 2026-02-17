"""
Test script for new features
Run this to verify encryption, MySQL adapter, and enhanced agents
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from services.encryption import encrypt_credentials, decrypt_credentials
from utils.db_helpers import get_decrypted_db_config


def test_encryption():
    """Test DB credentials encryption"""
    print("\n" + "="*60)
    print("TEST 1: DB Credentials Encryption")
    print("="*60)
    
    # Test data
    db_config = {
        "host": "localhost",
        "port": 5432,
        "database": "testdb",
        "username": "testuser",
        "password": "secret123"
    }
    
    print(f"Original config: {db_config}")
    
    # Encrypt
    encrypted = encrypt_credentials(db_config)
    print(f"\nEncrypted: {encrypted[:50]}...")
    
    # Decrypt
    decrypted = decrypt_credentials(encrypted)
    print(f"\nDecrypted: {decrypted}")
    
    # Verify
    assert decrypted == db_config, "Decryption failed!"
    print("\n✅ Encryption/Decryption: PASSED")
    
    # Test helper function
    workspace_config = {"encrypted": encrypted}
    result = get_decrypted_db_config(workspace_config)
    assert result == db_config, "Helper function failed!"
    print("✅ Helper function: PASSED")
    
    # Test legacy config
    legacy_result = get_decrypted_db_config(db_config)
    assert legacy_result == db_config, "Legacy compatibility failed!"
    print("✅ Legacy compatibility: PASSED")


def test_mysql_adapter():
    """Test MySQL adapter import"""
    print("\n" + "="*60)
    print("TEST 2: MySQL Adapter")
    print("="*60)
    
    try:
        from adapters.mysql import MySQLReader
        from adapters.base import DBReaderConfig
        
        print("✅ MySQL adapter imported successfully")
        
        # Create config
        config = DBReaderConfig(
            host="localhost",
            port=3306,
            database="testdb",
            username="user",
            password="pass",
            ssl_enabled=False,
            timeout_seconds=30
        )
        
        # Create reader
        reader = MySQLReader(config)
        print(f"✅ MySQL reader created: {reader}")
        
    except Exception as e:
        print(f"❌ MySQL adapter test failed: {e}")
        raise


def test_enhanced_agents():
    """Test enhanced agent imports"""
    print("\n" + "="*60)
    print("TEST 3: Enhanced Agents")
    print("="*60)
    
    try:
        from agents.report_agent import ReportAgentEngine
        from agents.analysis_agent import AnalysisAgentEngine
        
        # Create instances
        report_engine = ReportAgentEngine()
        analysis_engine = AnalysisAgentEngine()
        
        print(f"✅ Report Agent v{report_engine.version}: {report_engine.engine_type}")
        print(f"✅ Analysis Agent v{analysis_engine.version}: {analysis_engine.engine_type}")
        
        # Check features
        assert hasattr(report_engine, '_extract_intent_enhanced'), "Missing enhanced features"
        assert hasattr(analysis_engine, '_detect_anomalies'), "Missing analysis features"
        
        print("✅ All enhanced features present")
        
    except Exception as e:
        print(f"❌ Enhanced agents test failed: {e}")
        raise


def test_templates():
    """Test template system"""
    print("\n" + "="*60)
    print("TEST 4: Template System")
    print("="*60)
    
    try:
        import json
        
        template_file = os.path.join(
            os.path.dirname(__file__),
            '..',
            'backend',
            'templates',
            'agent_templates.json'
        )
        
        with open(template_file, 'r') as f:
            templates = json.load(f)
        
        print(f"✅ Loaded {len(templates)} templates")
        
        # Check template structure
        for template in templates:
            assert 'id' in template, "Missing template ID"
            assert 'name' in template, "Missing template name"
            assert 'workflow_template' in template, "Missing workflow"
        
        print("✅ All templates valid")
        
        # List categories
        categories = set(t.get('category') for t in templates)
        print(f"✅ Categories: {', '.join(sorted(categories))}")
        
        # List engine types
        engine_types = set(t.get('engine_type') for t in templates)
        print(f"✅ Engine types: {', '.join(sorted(engine_types))}")
        
    except Exception as e:
        print(f"❌ Template system test failed: {e}")
        raise


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🚀 TESTING NEW FEATURES")
    print("="*60)
    
    try:
        test_encryption()
        test_mysql_adapter()
        test_enhanced_agents()
        test_templates()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\n🎉 All high-priority features are working correctly!")
        print("\nNext steps:")
        print("1. Restart the backend server")
        print("2. Test via Swagger UI at http://localhost:8000/docs")
        print("3. Try the new /api/v1/templates endpoints")
        print("4. Create agents using enhanced Report and Analysis engines")
        print("\n")
        
    except Exception as e:
        print("\n" + "="*60)
        print(f"❌ TESTS FAILED: {e}")
        print("="*60)
        sys.exit(1)


if __name__ == "__main__":
    main()
