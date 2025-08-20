#!/usr/bin/env python3
"""
Comprehensive Grafana Dashboard Import Script
Automatically imports all dashboard JSON files to your Grafana instance
"""

import os
import json
import requests
import time
from pathlib import Path
from typing import List, Dict, Optional

class GrafanaDashboardImporter:
    """Imports all Grafana dashboards automatically"""
    
    def __init__(self):
        self.grafana_url = os.getenv('GRAFANA_URL')
        self.grafana_key = os.getenv('GRAFANA_API_KEY')
        self.data_dir = Path('data')
        
        # Dashboard import order (most important first)
        self.dashboard_priority = [
            'grafana_dashboard_professional.json',
            'grafana_dashboard_trading_system.json', 
            'grafana_dashboard_trading_signals.json',
            'grafana_dashboard_api_monitoring.json',
            'grafana_dashboard_basic_logs.json',
            'grafana_dashboard_simple_logs.json'
        ]
    
    def check_configuration(self) -> bool:
        """Check if Grafana configuration is valid"""
        if not self.grafana_url or not self.grafana_key:
            print("❌ Grafana credentials not found!")
            print("   Set these environment variables:")
            print("   export GRAFANA_URL=https://your-instance.grafana.net")
            print("   export GRAFANA_API_KEY=your_api_key_here")
            return False
        
        print(f"✅ Grafana URL: {self.grafana_url}")
        print(f"✅ API Key: {self.grafana_key[:8]}...{self.grafana_key[-4:]}")
        return True
    
    def test_connection(self) -> bool:
        """Test connection to Grafana instance"""
        try:
            headers = {'Authorization': f'Bearer {self.grafana_key}'}
            response = requests.get(f"{self.grafana_url}/api/health", headers=headers, timeout=10)
            
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Grafana connection successful")
                print(f"   Version: {health_data.get('version', 'Unknown')}")
                print(f"   Database: {health_data.get('database', 'Unknown')}")
                return True
            else:
                print(f"❌ Grafana health check failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def find_dashboards(self) -> List[Path]:
        """Find all dashboard JSON files"""
        dashboard_files = []
        
        for priority_file in self.dashboard_priority:
            file_path = self.data_dir / priority_file
            if file_path.exists():
                dashboard_files.append(file_path)
            else:
                print(f"⚠️  Priority dashboard not found: {priority_file}")
        
        # Also check for any other dashboard files
        all_dashboards = list(self.data_dir.glob('grafana_dashboard_*.json'))
        for dashboard in all_dashboards:
            if dashboard not in dashboard_files:
                dashboard_files.append(dashboard)
        
        return dashboard_files
    
    def prepare_dashboard_data(self, file_path: Path) -> Optional[Dict]:
        """Prepare dashboard data for import"""
        try:
            with open(file_path, 'r') as f:
                dashboard_data = json.load(f)
            
            # Ensure dashboard has required fields
            if 'dashboard' not in dashboard_data:
                dashboard_data = {'dashboard': dashboard_data}
            
            # Set folder to organize dashboards
            if 'folderId' not in dashboard_data:
                dashboard_data['folderId'] = 0  # General folder
            
            # Set overwrite to true to update existing dashboards
            dashboard_data['overwrite'] = True
            
            return dashboard_data
            
        except Exception as e:
            print(f"❌ Error reading {file_path.name}: {e}")
            return None
    
    def import_dashboard(self, file_path: Path, dashboard_data: Dict) -> bool:
        """Import a single dashboard to Grafana"""
        try:
            print(f"📤 Importing {file_path.name}...")
            
            headers = {
                'Authorization': f'Bearer {self.grafana_key}',
                'Content-Type': 'application/json'
            }
            
            import_url = f"{self.grafana_url}/api/dashboards/import"
            
            response = requests.post(
                import_url,
                headers=headers,
                json=dashboard_data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                dashboard_id = result.get('id', 'Unknown')
                dashboard_url = f"{self.grafana_url}/d/{dashboard_id}"
                
                print(f"✅ Successfully imported!")
                print(f"   Dashboard ID: {dashboard_id}")
                print(f"   View at: {dashboard_url}")
                return True
                
            elif response.status_code == 412:
                # Dashboard already exists, try to update
                print(f"⚠️  Dashboard already exists, updating...")
                return self.update_existing_dashboard(dashboard_data)
                
            else:
                print(f"❌ Import failed: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Error importing {file_path.name}: {e}")
            return False
    
    def update_existing_dashboard(self, dashboard_data: Dict) -> bool:
        """Update an existing dashboard"""
        try:
            # Get dashboard by title
            title = dashboard_data['dashboard'].get('title', 'Unknown')
            search_url = f"{self.grafana_url}/api/search?query={title}"
            
            headers = {'Authorization': f'Bearer {self.grafana_key}'}
            search_response = requests.get(search_url, headers=headers, timeout=10)
            
            if search_response.status_code == 200:
                search_results = search_response.json()
                if search_results:
                    dashboard_uid = search_results[0].get('uid')
                    if dashboard_uid:
                        # Get current dashboard
                        get_url = f"{self.grafana_url}/api/dashboards/uid/{dashboard_uid}"
                        get_response = requests.get(get_url, headers=headers, timeout=10)
                        
                        if get_response.status_code == 200:
                            current_data = get_response.json()
                            current_data['dashboard'].update(dashboard_data['dashboard'])
                            current_data['overwrite'] = True
                            
                            # Update dashboard
                            update_url = f"{self.grafana_url}/api/dashboards/db"
                            update_response = requests.post(
                                update_url,
                                headers=headers,
                                json=current_data,
                                timeout=30
                            )
                            
                            if update_response.status_code == 200:
                                result = update_response.json()
                                dashboard_id = result.get('id', 'Unknown')
                                dashboard_url = f"{self.grafana_url}/d/{dashboard_id}"
                                
                                print(f"✅ Successfully updated!")
                                print(f"   Dashboard ID: {dashboard_id}")
                                print(f"   View at: {dashboard_url}")
                                return True
                
            print(f"❌ Could not update existing dashboard")
            return False
            
        except Exception as e:
            print(f"❌ Error updating dashboard: {e}")
            return False
    
    def import_all_dashboards(self) -> bool:
        """Import all available dashboards"""
        print("🔍 Finding dashboard files...")
        dashboard_files = self.find_dashboards()
        
        if not dashboard_files:
            print("❌ No dashboard files found!")
            return False
        
        print(f"📊 Found {len(dashboard_files)} dashboard(s) to import")
        print()
        
        success_count = 0
        failed_count = 0
        
        for dashboard_file in dashboard_files:
            print(f"🔄 Processing {dashboard_file.name}...")
            
            # Prepare dashboard data
            dashboard_data = self.prepare_dashboard_data(dashboard_file)
            if not dashboard_data:
                failed_count += 1
                continue
            
            # Import dashboard
            if self.import_dashboard(dashboard_file, dashboard_data):
                success_count += 1
            else:
                failed_count += 1
            
            # Small delay between imports
            time.sleep(1)
            print()
        
        # Summary
        print("=" * 60)
        print("📋 Import Summary:")
        print("=" * 60)
        print(f"✅ Successful: {success_count}")
        print(f"❌ Failed: {failed_count}")
        print(f"📊 Total: {len(dashboard_files)}")
        
        if success_count > 0:
            print(f"\n🎉 {success_count} dashboard(s) imported successfully!")
            print(f"🌐 View your dashboards at: {self.grafana_url}")
            print(f"📚 Check docs/OBSERVABILITY.md for dashboard usage")
        
        return success_count > 0
    
    def run(self) -> bool:
        """Run the complete import process"""
        print("🚀 Grafana Dashboard Import Tool")
        print("=" * 60)
        
        # Check configuration
        if not self.check_configuration():
            return False
        
        print()
        
        # Test connection
        if not self.test_connection():
            return False
        
        print()
        
        # Import all dashboards
        success = self.import_all_dashboards()
        
        return success

def main():
    """Main function"""
    importer = GrafanaDashboardImporter()
    success = importer.run()
    
    if success:
        print("\n🎉 All dashboards imported successfully!")
        print("Your Kite-Trade observability stack is now complete!")
    else:
        print("\n❌ Dashboard import failed. Check the errors above.")
        print("Make sure your Grafana instance is running and accessible.")

if __name__ == "__main__":
    main()
