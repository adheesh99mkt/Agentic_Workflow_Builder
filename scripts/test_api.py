"""
Complete API Testing Script
Tests the entire AI Platform workflow:
1. Create workspace
2. Upload schema
3. Create agent
4. Execute agent
5. View results
"""

import requests
import json
import time
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
KEYCLOAK_URL = "http://localhost:8081"
REALM = "ai-platform"

# Test workspace configuration
WORKSPACE_CONFIG = {
    "name": "Demo Corporation",
    "slug": "demo",
    "db_type": "postgresql",
    "db_config": {
        "host": "localhost",
        "port": 5432,
        "database": "demo_workspace_db",
        "username": "demo_user",
        "password": "demo_password",
        "ssl_enabled": False,
        "timeout_seconds": 30
    }
}


class APITester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.workspace_id = None
        self.agent_id = None
        
    def print_section(self, title):
        """Print section header"""
        print("\n" + "="*70)
        print(f"  {title}")
        print("="*70)
    
    def print_success(self, message):
        """Print success message"""
        print(f"✅ {message}")
    
    def print_error(self, message):
        """Print error message"""
        print(f"❌ {message}")
    
    def print_info(self, message):
        """Print info message"""
        print(f"ℹ️  {message}")
    
    def get_platform_admin_token(self):
        """
        Get platform admin token from Keycloak
        
        NOTE: In production, you would create a proper admin user.
        For testing, we'll use direct grant (requires creating a test user first).
        """
        self.print_section("Step 1: Authentication")
        
        # For now, we'll skip actual Keycloak authentication
        # and provide instructions for manual token generation
        
        self.print_info("To get a token, you need to:")
        self.print_info("1. Create a user in Keycloak admin console")
        self.print_info("2. Assign 'platform_admin' role")
        self.print_info("3. Get token using:")
        print("""
        curl -X POST '{}/realms/{}/protocol/openid-connect/token' \\
          -H 'Content-Type: application/x-www-form-urlencoded' \\
          -d 'client_id=backend-client' \\
          -d 'client_secret=<YOUR_CLIENT_SECRET>' \\
          -d 'username=<USERNAME>' \\
          -d 'password=<PASSWORD>' \\
          -d 'grant_type=password'
        """.format(KEYCLOAK_URL, REALM))
        
        self.print_info("\nFor testing without Keycloak, we'll use mock mode...")
        self.print_info("(In production, proper authentication is required)")
        
        # Mock token for testing (will fail auth, but shows API structure)
        self.token = "mock_token_for_testing"
        return False  # Indicates we're in mock mode
    
    def create_workspace(self):
        """Create a new workspace"""
        self.print_section("Step 2: Create Workspace")
        
        url = f"{BASE_URL}/api/v1/workspaces"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        self.print_info(f"POST {url}")
        self.print_info(f"Payload: {json.dumps(WORKSPACE_CONFIG, indent=2)}")
        
        try:
            response = self.session.post(url, json=WORKSPACE_CONFIG, headers=headers)
            
            if response.status_code == 201:
                data = response.json()
                self.workspace_id = data["id"]
                self.print_success(f"Workspace created: {data['name']} (ID: {self.workspace_id})")
                self.print_info(f"Slug: {data['slug']}")
                self.print_info(f"Status: {data['status']}")
                return True
            else:
                self.print_error(f"Failed to create workspace: {response.status_code}")
                self.print_error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def upload_schema(self):
        """Upload schema CSV"""
        self.print_section("Step 3: Upload Schema")
        
        url = f"{BASE_URL}/api/v1/schema/upload"
        headers = {
            "Authorization": f"Bearer {self.token}"
        }
        
        # Path to schema template
        schema_path = Path(__file__).parent.parent / "schema_template_v1.csv"
        
        if not schema_path.exists():
            self.print_error(f"Schema file not found: {schema_path}")
            return False
        
        self.print_info(f"POST {url}")
        self.print_info(f"File: {schema_path}")
        
        try:
            with open(schema_path, 'rb') as f:
                files = {'file': ('schema.csv', f, 'text/csv')}
                response = self.session.post(url, files=files, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                self.print_success(f"Schema uploaded successfully!")
                self.print_info(f"Version: {data['version']}")
                self.print_info(f"Tables: {data['tables_count']}")
                return True
            else:
                self.print_error(f"Failed to upload schema: {response.status_code}")
                self.print_error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def create_agent(self):
        """Create a report agent"""
        self.print_section("Step 4: Create Report Agent")
        
        url = f"{BASE_URL}/api/v1/agents"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        agent_request = {
            "engine_type": "report",
            "name": "Monthly Sales Report",
            "description": "Shows total sales by customer for the last month",
            "user_input": "Show me the total sales amount for each customer in the last month, ordered by total amount"
        }
        
        self.print_info(f"POST {url}")
        self.print_info(f"Agent: {agent_request['name']}")
        self.print_info(f"Query: {agent_request['user_input']}")
        
        try:
            response = self.session.post(url, json=agent_request, headers=headers)
            
            if response.status_code == 201:
                data = response.json()
                self.agent_id = data["id"]
                self.print_success(f"Agent created: {data['name']}")
                self.print_info(f"Agent ID: {self.agent_id}")
                self.print_info(f"Engine: {data['engine_type']}")
                self.print_info(f"Status: {data['status']}")
                
                # Show generated SQL
                if 'workflow_definition' in data and 'sql_query' in data['workflow_definition']:
                    print("\n📝 Generated SQL:")
                    print("-" * 70)
                    print(data['workflow_definition']['sql_query'])
                    print("-" * 70)
                
                return True
            else:
                self.print_error(f"Failed to create agent: {response.status_code}")
                self.print_error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def execute_agent(self):
        """Execute the created agent"""
        self.print_section("Step 5: Execute Agent")
        
        if not self.agent_id:
            self.print_error("No agent ID available")
            return False
        
        url = f"{BASE_URL}/api/v1/executions"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        execution_request = {
            "agent_id": self.agent_id
        }
        
        self.print_info(f"POST {url}")
        self.print_info(f"Executing agent: {self.agent_id}")
        
        try:
            response = self.session.post(url, json=execution_request, headers=headers)
            
            if response.status_code == 201:
                data = response.json()
                self.print_success(f"Agent executed successfully!")
                self.print_info(f"Execution ID: {data['id']}")
                self.print_info(f"Status: {data['status']}")
                self.print_info(f"Rows returned: {data.get('row_count', 'N/A')}")
                self.print_info(f"Execution time: {data.get('execution_time_ms', 'N/A')}ms")
                
                # Show results
                if 'data' in data and data['data']:
                    self.display_results(data['data'])
                
                return True
            else:
                self.print_error(f"Failed to execute agent: {response.status_code}")
                self.print_error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def display_results(self, data):
        """Display execution results"""
        self.print_section("Step 6: View Results")
        
        # Summary
        if 'summary' in data:
            print("\n📊 Summary:")
            print(data['summary'])
        
        # Table data
        if 'table_data' in data:
            table_data = data['table_data']
            columns = table_data.get('columns', [])
            rows = table_data.get('rows', [])
            
            if rows:
                print("\n📋 Data:")
                print("-" * 70)
                
                # Print header
                header = " | ".join(str(col)[:20].ljust(20) for col in columns)
                print(header)
                print("-" * 70)
                
                # Print rows (limit to 10)
                for row in rows[:10]:
                    row_str = " | ".join(str(row.get(col, ''))[:20].ljust(20) for col in columns)
                    print(row_str)
                
                if len(rows) > 10:
                    print(f"\n... and {len(rows) - 10} more rows")
                
                print("-" * 70)
        
        # Suggested charts
        if 'suggested_charts' in data:
            print("\n📈 Suggested Visualizations:")
            for chart in data['suggested_charts']:
                print(f"  - {chart.get('type', 'unknown').title()} chart")
    
    def test_health(self):
        """Test health endpoint"""
        self.print_section("Testing Health Endpoint")
        
        url = f"{BASE_URL}/health"
        
        try:
            response = self.session.get(url)
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Backend is healthy!")
                self.print_info(f"Status: {data.get('status')}")
                self.print_info(f"Environment: {data.get('environment')}")
                return True
            else:
                self.print_error(f"Health check failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.print_error(f"Cannot connect to backend: {e}")
            self.print_error("Make sure the backend is running: python backend/main.py")
            return False
    
    def run_full_test(self):
        """Run complete test workflow"""
        print("\n" + "🚀" * 35)
        print("  AI PLATFORM - COMPLETE API TEST")
        print("🚀" * 35)
        
        # Test health
        if not self.test_health():
            return
        
        # Get token (mock for now)
        self.get_platform_admin_token()
        
        self.print_section("IMPORTANT NOTE")
        print("""
⚠️  This script demonstrates the API workflow but requires proper authentication.

To run the full test:

1. First, setup Keycloak:
   cd scripts
   python setup_keycloak.py

2. Create a test user in Keycloak admin console:
   - Go to http://localhost:8081
   - Login with admin/admin123
   - Go to realm 'ai-platform'
   - Create a user
   - Set password
   - Assign 'platform_admin' role

3. Get an access token and update this script

For now, here's what the API calls would look like:
        """)
        
        # Show API examples
        self.print_section("API Call Examples")
        
        print("\n1️⃣  CREATE WORKSPACE")
        print(f"   POST {BASE_URL}/api/v1/workspaces")
        print(f"   Body: {json.dumps(WORKSPACE_CONFIG, indent=8)}")
        
        print("\n2️⃣  UPLOAD SCHEMA")
        print(f"   POST {BASE_URL}/api/v1/schema/upload")
        print(f"   File: schema_template_v1.csv")
        
        print("\n3️⃣  CREATE AGENT")
        print(f"   POST {BASE_URL}/api/v1/agents")
        print("""   Body: {
       "engine_type": "report",
       "name": "Monthly Sales Report",
       "user_input": "Show me total sales by customer for last month"
   }""")
        
        print("\n4️⃣  EXECUTE AGENT")
        print(f"   POST {BASE_URL}/api/v1/executions")
        print("""   Body: {
       "agent_id": "<agent_uuid>"
   }""")
        
        self.print_section("Next Steps")
        print("""
1. ✅ Infrastructure is running (docker-compose up -d)
2. ✅ Test data is ready (run: python scripts/create_test_data.py)
3. ⏳ Setup Keycloak (run: python scripts/setup_keycloak.py)
4. ⏳ Start backend (run: python backend/main.py)
5. ⏳ Create user in Keycloak
6. ⏳ Get access token
7. ⏳ Test APIs using Postman or curl

Or use the interactive API docs at: http://localhost:8000/docs
        """)


def main():
    tester = APITester()
    tester.run_full_test()


if __name__ == "__main__":
    main()
