#!/usr/bin/env python3
"""
Test Grafana API Key Permissions
Check what operations your API key can perform
"""

import os
import requests

def test_endpoints():
    """Test various Grafana API endpoints to check permissions"""
    
    grafana_url = os.getenv('GRAFANA_URL')
    grafana_key = os.getenv('GRAFANA_API_KEY')
    
    if not grafana_url or not grafana_key:
        print("❌ Grafana credentials not found")
        return
    
    headers = {'Authorization': f'Bearer {grafana_key}'}
    
    print("🔍 Testing Grafana API Key Permissions")
    print("=" * 50)
    print(f"URL: {grafana_url}")
    print(f"API Key: {grafana_key[:20]}...{grafana_key[-10:]}")
    print()
    
    # Test various endpoints
    endpoints = [
        ("Health Check", "/api/health", "GET"),
        ("User Info", "/api/user", "GET"),
        ("Organizations", "/api/orgs", "GET"),
        ("Data Sources", "/api/datasources", "GET"),
        ("Dashboards", "/api/search", "GET"),
        ("Dashboard Import", "/api/dashboards/import", "POST"),
        ("Admin Stats", "/api/admin/stats", "GET"),
    ]
    
    for name, endpoint, method in endpoints:
        try:
            if method == "GET":
                response = requests.get(f"{grafana_url}{endpoint}", headers=headers, timeout=10)
            else:
                response = requests.post(f"{grafana_url}{endpoint}", headers=headers, timeout=10)
            
            status = response.status_code
            if status == 200:
                print(f"✅ {name}: {status} - Access granted")
            elif status == 401:
                print(f"❌ {name}: {status} - Unauthorized")
            elif status == 403:
                print(f"🚫 {name}: {status} - Forbidden")
            else:
                print(f"⚠️  {name}: {status} - {response.text[:100]}")
                
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
    
    print()
    print("📚 Next Steps:")
    print("1. If dashboard import is unauthorized, you'll need to:")
    print("   - Create a new API key with 'Admin' role")
    print("   - Or manually import dashboards via Grafana UI")
    print("2. Check your Grafana user permissions")
    print("3. Verify the API key hasn't expired")

if __name__ == "__main__":
    test_endpoints()
