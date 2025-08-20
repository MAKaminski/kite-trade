#!/usr/bin/env python3
"""
Fix Grafana Dashboards and Metrics Issues
This script addresses two main problems:
1. Missing incremental dashboards in Grafana
2. Limited metrics streaming to Prometheus (only 16 instead of full set)
"""

import os
import sys
import time
import subprocess
import requests
from pathlib import Path

class GrafanaMetricsFixer:
    """Fixes Grafana dashboard and metrics issues"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.config_dir = self.project_root / "config"
        self.data_dir = self.project_root / "data"
        self.scripts_dir = self.project_root / "scripts"
        
    def fix_dashboards(self):
        """Fix missing dashboards by copying them to provisioning directory"""
        print("🔧 Fixing missing dashboards...")
        
        # Source and destination directories
        source_dir = self.data_dir
        dest_dir = self.config_dir / "grafana" / "provisioning" / "dashboards"
        
        # Ensure destination directory exists
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Find all dashboard files
        dashboard_files = list(source_dir.glob("grafana_dashboard_*.json"))
        
        if not dashboard_files:
            print("❌ No dashboard files found in data/ directory")
            return False
        
        print(f"📊 Found {len(dashboard_files)} dashboard files")
        
        # Copy dashboards to provisioning directory
        copied_count = 0
        for dashboard_file in dashboard_files:
            dest_file = dest_dir / dashboard_file.name
            try:
                # Copy the file
                import shutil
                shutil.copy2(dashboard_file, dest_file)
                print(f"  ✅ Copied: {dashboard_file.name}")
                copied_count += 1
            except Exception as e:
                print(f"  ❌ Failed to copy {dashboard_file.name}: {e}")
        
        print(f"📋 Successfully copied {copied_count}/{len(dashboard_files)} dashboards")
        return copied_count > 0
    
    def start_metrics_server(self):
        """Start the metrics server to generate more metrics"""
        print("🚀 Starting metrics server...")
        
        # Check if metrics server is already running
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                print("✅ Metrics server is already running")
                return True
        except:
            pass
        
        # Start metrics server
        try:
            cmd = [
                sys.executable, 
                str(self.project_root / "src" / "metrics_server.py"),
                "kite-trade-system",
                "8000"
            ]
            
            # Start in background
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.project_root
            )
            
            # Wait for server to start
            print("  ⏳ Waiting for metrics server to start...")
            time.sleep(5)
            
            # Test if server is responding
            try:
                response = requests.get("http://localhost:8000/health", timeout=5)
                if response.status_code == 200:
                    print("✅ Metrics server started successfully")
                    return True
                else:
                    print(f"❌ Metrics server responded with status {response.status_code}")
                    return False
            except Exception as e:
                print(f"❌ Metrics server not responding: {e}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start metrics server: {e}")
            return False
    
    def restart_grafana_agent(self):
        """Restart Grafana agent to pick up new dashboards"""
        print("🔄 Restarting Grafana agent...")
        
        try:
            # Stop existing agent
            subprocess.run(["pkill", "-f", "grafana-agent"], check=False)
            time.sleep(2)
            
            # Start new agent
            cmd = [
                "grafana-agent",
                "--config.file=" + str(self.config_dir / "grafana-agent.yaml")
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.project_root
            )
            
            # Wait for agent to start
            print("  ⏳ Waiting for Grafana agent to start...")
            time.sleep(5)
            
            # Check if agent is running
            result = subprocess.run(["pgrep", "-f", "grafana-agent"], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Grafana agent restarted successfully")
                return True
            else:
                print("❌ Grafana agent failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to restart Grafana agent: {e}")
            return False
    
    def verify_metrics(self):
        """Verify that metrics are being generated"""
        print("📊 Verifying metrics generation...")
        
        try:
            # Check metrics server
            response = requests.get("http://localhost:8000/metrics", timeout=5)
            if response.status_code == 200:
                metrics_count = len([line for line in response.text.split('\n') if line and not line.startswith('#')])
                print(f"  ✅ Metrics server: {metrics_count} metrics")
            else:
                print(f"  ❌ Metrics server: HTTP {response.status_code}")
                return False
        except Exception as e:
            print(f"  ❌ Metrics server: {e}")
            return False
        
        try:
            # Check Grafana agent
            response = requests.get("http://localhost:12345/metrics", timeout=5)
            if response.status_code == 200:
                metrics_count = len([line for line in response.text.split('\n') if line and not line.startswith('#')])
                print(f"  ✅ Grafana agent: {metrics_count} metrics")
                return metrics_count > 100  # Should have significantly more metrics now
            else:
                print(f"  ❌ Grafana agent: HTTP {response.status_code}")
                return False
        except Exception as e:
            print(f"  ❌ Grafana agent: {e}")
            return False
    
    def run_import_script(self):
        """Run the dashboard import script as a backup"""
        print("📥 Running dashboard import script...")
        
        try:
            import_script = self.scripts_dir / "import_all_dashboards.py"
            if import_script.exists():
                result = subprocess.run([
                    sys.executable, str(import_script)
                ], capture_output=True, text=True, cwd=self.project_root)
                
                if result.returncode == 0:
                    print("✅ Dashboard import script completed successfully")
                    return True
                else:
                    print(f"⚠️  Dashboard import script had issues: {result.stderr}")
                    return False
            else:
                print("⚠️  Dashboard import script not found")
                return False
        except Exception as e:
            print(f"❌ Failed to run import script: {e}")
            return False
    
    def fix_all(self):
        """Run all fixes"""
        print("🚀 Starting comprehensive Grafana and metrics fix...")
        print("=" * 60)
        
        success_count = 0
        total_steps = 5
        
        # Step 1: Fix dashboards
        if self.fix_dashboards():
            success_count += 1
        print()
        
        # Step 2: Start metrics server
        if self.start_metrics_server():
            success_count += 1
        print()
        
        # Step 3: Restart Grafana agent
        if self.restart_grafana_agent():
            success_count += 1
        print()
        
        # Step 4: Verify metrics
        if self.verify_metrics():
            success_count += 1
        print()
        
        # Step 5: Run import script as backup
        if self.run_import_script():
            success_count += 1
        print()
        
        # Summary
        print("=" * 60)
        print(f"📋 Fix Summary: {success_count}/{total_steps} steps completed successfully")
        
        if success_count == total_steps:
            print("🎉 All issues fixed successfully!")
            print("\n📊 Expected Results:")
            print("  ✅ Dashboards should now appear in Grafana")
            print("  ✅ Metrics count should increase significantly (>100)")
            print("  ✅ Real-time data should flow to dashboards")
        else:
            print("⚠️  Some issues remain. Check the output above for details.")
        
        return success_count == total_steps

def main():
    """Main entry point"""
    fixer = GrafanaMetricsFixer()
    
    try:
        success = fixer.fix_all()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Fix interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
