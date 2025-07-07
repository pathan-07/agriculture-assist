import requests
import json
import sys

# Get backend URL from frontend .env
with open('/app/frontend/.env', 'r') as f:
    for line in f:
        if line.startswith('REACT_APP_BACKEND_URL='):
            BACKEND_URL = line.strip().split('=')[1].strip('"\'')
            break

# Ensure the URL doesn't have quotes
BACKEND_URL = BACKEND_URL.strip('"\'')
API_URL = f"{BACKEND_URL}/api"

print(f"Testing against API URL: {API_URL}")

# Test root endpoint
def test_root_endpoint():
    try:
        print(f"Testing root endpoint: {API_URL}/")
        response = requests.get(f"{API_URL}/")
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text}")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "KrishiMitra" in data["message"]
        print("✅ Root endpoint test passed")
        return True
    except Exception as e:
        print(f"❌ Root endpoint test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("Testing KrishiMitra Root Endpoint...")
    success = test_root_endpoint()
    sys.exit(0 if success else 1)