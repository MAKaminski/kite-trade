#!/usr/bin/env python3
"""
Grafana Dashboard Deployment Script
Automatically imports dashboards to your Grafana instance
"""

import os
import json
import requests
from pathlib import Path

def deploy_dashboards():
    """Deploy all dashboard JSON files to Grafana"""
    
    # Get Grafana configuration
    grafana_url = os.getenv('GRAFANA_URL')
    grafana_key = os.getenv('GRAFANA_API_KEY')
    
    if not grafana_url or not grafana_key:
        print("❌ Grafana credentials not found. Set GRAFANA_URL and GRAFANA_API_KEY")
        return False
    
    # Headers for API requests
    headers = {
        'Authorization': f'Bearer {grafana_key}',
        'Content-Type': 'application/json'
    }
    
    # Find dashboard files
    data_dir = Path('data')
    dashboard_files = list(data_dir.glob('grafana_dashboard_*.json'))
    
    if not dashboard_files:
        print("❌ No dashboard files found in data/ directory")
        return False
    
    print(f"🚀 Found {len(dashboard_files)} dashboard(s) to deploy")
    print(f"📊 Grafana URL: {grafana_url}")
    print()
    
    success_count = 0
    
    for dashboard_file in dashboard_files:
        try:
            print(f"📤 Deploying {dashboard_file.name}...")
            
            # Read dashboard JSON
            with open(dashboard_file, 'r') as f:
                dashboard_data = json.load(f)
            
            # Import dashboard via Grafana API
            import_url = f"{grafana_url}/api/dashboards/import"
            
            response = requests.post(
                import_url,
                headers=headers,
                json=dashboard_data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                dashboard_id = result.get('id', 'Unknown')
                dashboard_url = f"{grafana_url}/d/{dashboard_id}"
                
                print(f"✅ Successfully deployed!")
                print(f"   Dashboard ID: {dashboard_id}")
                print(f"   View at: {dashboard_url}")
                success_count += 1
                
            else:
                print(f"❌ Failed to deploy {dashboard_file.name}")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ Error deploying {dashboard_file.name}: {e}")
    
    print()
    print(f"🎯 Deployment complete: {success_count}/{len(dashboard_files)} dashboards deployed")
    
    if success_count > 0:
        print(f"🌐 View your dashboards at: {grafana_url}")
        print("📚 For help with data sources, see: docs/OBSERVABILITY.md")
    
    return success_count > 0

def test_grafana_connection():
    """Test connection to Grafana instance"""
    grafana_url = os.getenv('GRAFANA_URL')
    grafana_key = os.getenv('GRAFANA_API_KEY')
    
    if not grafana_url or not grafana_key:
        return False
    
    try:
        headers = {'Authorization': f'Bearer {grafana_key}'}
        response = requests.get(f"{grafana_url}/api/health", headers=headers, timeout=10)
        return response.status_code == 200
    except:
        return False

def main():
    """Main deployment function"""
    print("🚀 Grafana Dashboard Deployment")
    print("=" * 50)
    
    # Test connection first
    if not test_grafana_connection():
        print("❌ Cannot connect to Grafana instance")
        print("   Check your GRAFANA_URL and GRAFANA_API_KEY")
        return
    
    print("✅ Grafana connection successful")
    print()
    
    # Deploy dashboards
    success = deploy_dashboards()
    
    if success:
        print("\n🎉 Deployment successful! Your dashboards are now live in Grafana.")
    else:
        print("\n❌ Deployment failed. Check the errors above.")

if __name__ == "__main__":
    main()
