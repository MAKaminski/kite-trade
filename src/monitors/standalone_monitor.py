#!/usr/bin/env python3
"""
Standalone Service Monitor
Runs in its own terminal for focused monitoring
"""

import os
import time
import sqlite3
from datetime import datetime, timedelta
from collections import defaultdict

# Add src directory to path for imports
import sys
import os
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import constants
from settings.constants import DATABASE_PATH

class StandaloneMonitor:
    """Standalone service monitoring dashboard"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.monitoring_active = True
        self.start_time = datetime.now()
        
    def start_monitoring(self):
        """Start the monitoring dashboard"""
        print("🔍 QQQ Trading System - Service Monitor Dashboard")
        print("=" * 80)
        
        try:
            while self.monitoring_active:
                self._display_dashboard()
                time.sleep(3)  # Update every 3 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Monitor stopped by user")
        except Exception as e:
            print(f"✗ Monitor error: {e}")
    
    def _display_dashboard(self):
        """Display the monitoring dashboard"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print("🔍 QQQ Trading System - Service Monitor Dashboard")
        print("=" * 80)
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Runtime: {self._get_runtime()}")
        print("=" * 80)
        
        # Database Overview
        self._display_database_overview()
        
        # Service Activity
        self._display_service_activity()
        
        # Recent Data
        self._display_recent_data()
        
        # System Status
        self._display_system_status()
        
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop monitoring")
    
    def _display_database_overview(self):
        """Display database overview"""
        print("\n📊 DATABASE OVERVIEW:")
        try:
            if os.path.exists(self.db_path):
                size_mb = os.path.getsize(self.db_path) / 1024 / 1024
                print(f"  Database: {self.db_path}")
                print(f"  Size: {size_mb:.2f} MB")
                
                # Get table counts
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                tables = ['vwap_data', 'sma_data', 'normalized_data', 'cross_over_status', 'trade_signals']
                for table in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        print(f"  {table}: {count:,} records")
                    except:
                        print(f"  {table}: 0 records")
                
                conn.close()
            else:
                print("  Database: Not found")
                
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_service_activity(self):
        """Display service activity status"""
        print("\n🔧 SERVICE ACTIVITY:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check recent activity in each table
            services = {
                'VWAP Data': ('vwap_data', 'created_at'),
                'SMA Data': ('sma_data', 'created_at'),
                'Normalized Data': ('normalized_data', 'created_at'),
                'Cross Detection': ('cross_over_status', 'created_at'),
                'Trade Signals': ('trade_signals', 'entry_time')
            }
            
            for service_name, (table, time_column) in services.items():
                try:
                    cursor.execute(f"SELECT MAX({time_column}) FROM {table}")
                    result = cursor.fetchone()
                    
                    if result and result[0]:
                        last_activity = datetime.fromisoformat(result[0].replace('Z', '+00:00'))
                        time_ago = self._get_time_ago(last_activity)
                        status = "🟢 ACTIVE" if time_ago.endswith("s ago") else "🟡 SLOW"
                        print(f"  {status} {service_name}: {time_ago}")
                    else:
                        print(f"  🔴 INACTIVE {service_name}: No data")
                        
                except Exception as e:
                    print(f"  ❌ ERROR {service_name}: {e}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Database connection error: {e}")
    
    def _display_recent_data(self):
        """Display recent data samples"""
        print("\n📈 RECENT DATA SAMPLES:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Recent VWAP and SMA values
            try:
                cursor.execute("""
                    SELECT v.sma_value, v.vwap_value, v.created_at
                    FROM normalized_data v
                    ORDER BY v.created_at DESC
                    LIMIT 3
                """)
                
                results = cursor.fetchall()
                if results:
                    print("  Latest Normalized Data:")
                    for i, (sma, vwap, timestamp) in enumerate(results, 1):
                        time_ago = self._get_time_ago(datetime.fromisoformat(timestamp.replace('Z', '+00:00')))
                        print(f"    {i}. SMA: ${sma:.2f} | VWAP: ${vwap:.2f} | {time_ago}")
                else:
                    print("  No normalized data available")
                    
            except Exception as e:
                print(f"  Error fetching normalized data: {e}")
            
            # Recent cross overs
            try:
                cursor.execute("""
                    SELECT cross_over_status, created_at
                    FROM cross_over_status
                    ORDER BY created_at DESC
                    LIMIT 3
                """)
                
                results = cursor.fetchall()
                if results:
                    print("  Recent Cross Overs:")
                    for status, timestamp in results:
                        time_ago = self._get_time_ago(datetime.fromisoformat(timestamp.replace('Z', '+00:00')))
                        status_icon = "🔄" if status == 1 else "➖"
                        print(f"    {status_icon} Cross: {status} | {time_ago}")
                        
            except Exception as e:
                print(f"  Error fetching cross overs: {e}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Database error: {e}")
    
    def _display_system_status(self):
        """Display system status information"""
        print("\n💻 SYSTEM STATUS:")
        
        # Runtime information
        runtime = datetime.now() - self.start_time
        hours = runtime.seconds // 3600
        minutes = (runtime.seconds % 3600) // 60
        seconds = runtime.seconds % 60
        
        print(f"  Monitor Runtime: {hours:02d}:{minutes:02d}:{seconds:02d}")
        print(f"  Update Frequency: Every 3 seconds")
        print(f"  Database Path: {self.db_path}")
        
        # Check for any recent errors
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check for recent errors in cross_over_status
            cursor.execute("""
                SELECT COUNT(*) FROM cross_over_status 
                WHERE cross_over_status = 0 
                AND created_at > datetime('now', '-5 minutes')
            """)
            
            recent_errors = cursor.fetchone()[0]
            if recent_errors > 0:
                print(f"  ⚠️  Recent Errors: {recent_errors} in last 5 minutes")
            else:
                print(f"  ✅ System Health: Good")
            
            conn.close()
            
        except Exception as e:
            print(f"  ❌ System check error: {e}")
    
    def _get_runtime(self) -> str:
        """Get formatted runtime"""
        runtime = datetime.now() - self.start_time
        hours = runtime.seconds // 3600
        minutes = (runtime.seconds % 3600) // 60
        seconds = runtime.seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def _get_time_ago(self, time_obj) -> str:
        """Get formatted time ago"""
        if not time_obj:
            return "N/A"
        time_diff = datetime.now() - time_obj
        if time_diff.seconds < 60:
            return f"{time_diff.seconds}s ago"
        elif time_diff.seconds < 3600:
            return f"{time_diff.seconds // 60}m ago"
        else:
            return f"{time_diff.seconds // 3600}h ago"

def main():
    """Main entry point for standalone monitor"""
    monitor = StandaloneMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
