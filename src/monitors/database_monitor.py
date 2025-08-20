#!/usr/bin/env python3
"""
Database Monitor
Focused terminal for monitoring database operations and storage
"""

import os
import time
import sqlite3
from datetime import datetime, timedelta

# Add src directory to path for imports
import sys
import os
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import constants
from settings.constants import DATABASE_PATH

class DatabaseMonitor:
    """Focused monitor for database operations"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.monitoring_active = True
        self.start_time = datetime.now()
        
    def start_monitoring(self):
        """Start the database monitoring"""
        print("🗄️  QQQ Trading System - Database Monitor")
        print("=" * 80)
        
        try:
            while self.monitoring_active:
                self._display_database_dashboard()
                time.sleep(3)  # Update every 3 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Database monitor stopped by user")
        except Exception as e:
            print(f"✗ Database monitor error: {e}")
    
    def _display_database_dashboard(self):
        """Display the database dashboard"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print("🗄️  QQQ Trading System - Database Monitor")
        print("=" * 80)
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Runtime: {self._get_runtime()}")
        print(f"💾 Database: {self.db_path}")
        print("=" * 80)
        
        # Database Overview
        self._display_database_overview()
        
        # Table Statistics
        self._display_table_statistics()
        
        # Data Flow
        self._display_data_flow()
        
        # Performance Metrics
        self._display_performance_metrics()
        
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop monitoring")
    
    def _display_database_overview(self):
        """Display database overview"""
        print("\n📊 DATABASE OVERVIEW:")
        
        try:
            if os.path.exists(self.db_path):
                # File size
                size_bytes = os.path.getsize(self.db_path)
                size_mb = size_bytes / 1024 / 1024
                size_kb = size_bytes / 1024
                
                if size_mb >= 1:
                    print(f"  File Size: {size_mb:.2f} MB")
                else:
                    print(f"  File Size: {size_kb:.1f} KB")
                
                # Last modified
                mtime = os.path.getmtime(self.db_path)
                last_modified = datetime.fromtimestamp(mtime)
                time_ago = self._get_time_ago(last_modified)
                print(f"  Last Modified: {time_ago}")
                
                # Database connection test
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    # Get SQLite version
                    cursor.execute("SELECT sqlite_version()")
                    sqlite_version = cursor.fetchone()[0]
                    print(f"  SQLite Version: {sqlite_version}")
                    
                    # Get database schema version
                    cursor.execute("PRAGMA user_version")
                    user_version = cursor.fetchone()[0]
                    print(f"  Schema Version: {user_version}")
                    
                    conn.close()
                    print(f"  🟢 Connection: Healthy")
                    
                except Exception as e:
                    print(f"  🔴 Connection: Failed - {e}")
            else:
                print(f"  🔴 Database: File not found")
                
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_table_statistics(self):
        """Display detailed table statistics"""
        print("\n📋 TABLE STATISTICS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' 
                ORDER BY name
            """)
            
            tables = cursor.fetchall()
            
            for (table_name,) in tables:
                try:
                    # Get record count
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    
                    # Get latest record timestamp
                    if table_name in ['vwap_data', 'sma_data', 'normalized_data', 'cross_over_status']:
                        time_column = 'created_at'
                    elif table_name == 'trade_signals':
                        time_column = 'entry_time'
                    else:
                        time_column = 'created_at'
                    
                    try:
                        cursor.execute(f"SELECT MAX({time_column}) FROM {table_name}")
                        latest_time = cursor.fetchone()[0]
                        
                        if latest_time:
                            time_ago = self._get_time_ago_str(latest_time)
                            print(f"  📊 {table_name}: {count:,} records | Last: {time_ago}")
                        else:
                            print(f"  📊 {table_name}: {count:,} records | Last: Never")
                    except:
                        print(f"  📊 {table_name}: {count:,} records")
                        
                except Exception as e:
                    print(f"  ❌ {table_name}: Error - {e}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_data_flow(self):
        """Display data flow between tables"""
        print("\n🔄 DATA FLOW:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check data synchronization
            cursor.execute("""
                SELECT 
                    COUNT(*) as vwap_count,
                    COUNT(*) as sma_count,
                    COUNT(*) as normalized_count
                FROM (
                    SELECT v.created_at as vwap_time, s.created_at as sma_time, n.created_at as norm_time
                    FROM vwap_data v
                    LEFT JOIN sma_data s ON v.created_at = s.created_at
                    LEFT JOIN normalized_data n ON v.created_at = n.created_at
                    WHERE v.created_at > datetime('now', '-5 minutes')
                )
            """)
            
            sync_result = cursor.fetchone()
            if sync_result:
                print(f"  📊 Last 5 minutes:")
                print(f"    VWAP Records: {sync_result[0]}")
                print(f"    SMA Records: {sync_result[1]}")
                print(f"    Normalized Records: {sync_result[2]}")
            
            # Check for orphaned records
            cursor.execute("""
                SELECT COUNT(*) FROM vwap_data v
                LEFT JOIN sma_data s ON v.created_at = s.created_at
                WHERE s.created_at IS NULL
                AND v.created_at > datetime('now', '-1 hour')
            """)
            
            orphaned_vwap = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM sma_data s
                LEFT JOIN vwap_data v ON s.created_at = v.created_at
                WHERE v.created_at IS NULL
                AND s.created_at > datetime('now', '-1 hour')
            """)
            
            orphaned_sma = cursor.fetchone()[0]
            
            if orphaned_vwap > 0 or orphaned_sma > 0:
                print(f"  ⚠️  Data Sync Issues:")
                if orphaned_vwap > 0:
                    print(f"    Orphaned VWAP: {orphaned_vwap}")
                if orphaned_sma > 0:
                    print(f"    Orphaned SMA: {orphaned_sma}")
            else:
                print(f"  ✅ Data Sync: Good")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_performance_metrics(self):
        """Display database performance metrics"""
        print("\n⚡ PERFORMANCE METRICS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get database performance info
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            
            total_size = page_count * page_size
            total_size_mb = total_size / 1024 / 1024
            
            print(f"  📏 Database Pages: {page_count:,}")
            print(f"  📏 Page Size: {page_size:,} bytes")
            print(f"  📏 Total Size: {total_size_mb:.2f} MB")
            
            # Check for fragmentation
            cursor.execute("PRAGMA integrity_check")
            integrity = cursor.fetchone()[0]
            
            if integrity == "ok":
                print(f"  ✅ Integrity: Good")
            else:
                print(f"  ⚠️  Integrity: {integrity}")
            
            # Check journal mode
            cursor.execute("PRAGMA journal_mode")
            journal_mode = cursor.fetchone()[0]
            print(f"  📝 Journal Mode: {journal_mode}")
            
            # Check synchronous mode
            cursor.execute("PRAGMA synchronous")
            sync_mode = cursor.fetchone()[0]
            print(f"  🔄 Sync Mode: {sync_mode}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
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
    
    def _get_time_ago_str(self, timestamp_str) -> str:
        """Get formatted time ago from timestamp string"""
        if not timestamp_str:
            return "N/A"
        
        try:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            return self._get_time_ago(timestamp)
        except:
            return "Invalid timestamp"

def main():
    """Main entry point for database monitor"""
    monitor = DatabaseMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
