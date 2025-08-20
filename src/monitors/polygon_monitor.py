#!/usr/bin/env python3
"""
Polygon API Monitor
Focused terminal for monitoring Polygon.io API calls and responses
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
from settings.constants import DATABASE_PATH, TICKER

class PolygonAPIMonitor:
    """Focused monitor for Polygon API operations"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.monitoring_active = True
        self.start_time = datetime.now()
        
    def start_monitoring(self):
        """Start the Polygon API monitoring"""
        print("📡 QQQ Trading System - Polygon API Monitor")
        print("=" * 80)
        
        try:
            while self.monitoring_active:
                self._display_polygon_dashboard()
                time.sleep(2)  # Update every 2 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Polygon monitor stopped by user")
        except Exception as e:
            print(f"✗ Polygon monitor error: {e}")
    
    def _display_polygon_dashboard(self):
        """Display the Polygon API dashboard"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print("📡 QQQ Trading System - Polygon API Monitor")
        print("=" * 80)
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Runtime: {self._get_runtime()}")
        print(f"🎯 Ticker: {TICKER}")
        print("=" * 80)
        
        # API Call Statistics
        self._display_api_statistics()
        
        # Recent API Data
        self._display_recent_api_data()
        
        # API Performance
        self._display_api_performance()
        
        # Error Tracking
        self._display_error_tracking()
        
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop monitoring")
    
    def _display_api_statistics(self):
        """Display API call statistics"""
        print("\n📊 API CALL STATISTICS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # VWAP data statistics
            cursor.execute("SELECT COUNT(*) FROM vwap_data")
            vwap_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT MAX(created_at) FROM vwap_data")
            vwap_last = cursor.fetchone()[0]
            
            # SMA data statistics
            cursor.execute("SELECT COUNT(*) FROM sma_data")
            sma_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT MAX(created_at) FROM sma_data")
            sma_last = cursor.fetchone()[0]
            
            print(f"  VWAP Data:")
            print(f"    Total Calls: {vwap_count:,}")
            print(f"    Last Call: {self._get_time_ago_str(vwap_last)}")
            
            print(f"  SMA Data:")
            print(f"    Total Calls: {sma_count:,}")
            print(f"    Last Call: {self._get_time_ago_str(sma_last)}")
            
            # Calculate call frequency
            if vwap_count > 0 and vwap_last:
                vwap_last_time = datetime.fromisoformat(vwap_last.replace('Z', '+00:00'))
                time_diff = datetime.now() - vwap_last_time
                if time_diff.seconds < 60:
                    print(f"  📡 API Status: ACTIVE (last call {time_diff.seconds}s ago)")
                else:
                    print(f"  ⚠️  API Status: SLOW (last call {time_diff.seconds//60}m ago)")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_recent_api_data(self):
        """Display recent API data samples"""
        print("\n📈 RECENT API DATA:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Latest VWAP values
            cursor.execute("""
                SELECT value, timestamp, created_at
                FROM vwap_data
                ORDER BY created_at DESC
                LIMIT 5
            """)
            
            vwap_results = cursor.fetchall()
            if vwap_results:
                print("  Latest VWAP Values:")
                for i, (value, api_timestamp, created_at) in enumerate(vwap_results, 1):
                    time_ago = self._get_time_ago_str(created_at)
                    print(f"    {i}. ${value:.2f} | API: {api_timestamp} | DB: {time_ago}")
            
            # Latest SMA values
            cursor.execute("""
                SELECT value, timestamp, created_at
                FROM sma_data
                ORDER BY created_at DESC
                LIMIT 5
            """)
            
            sma_results = cursor.fetchall()
            if sma_results:
                print("  Latest SMA Values:")
                for i, (value, api_timestamp, created_at) in enumerate(sma_results, 1):
                    time_ago = self._get_time_ago_str(created_at)
                    print(f"    {i}. ${value:.2f} | API: {api_timestamp} | DB: {time_ago}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_api_performance(self):
        """Display API performance metrics"""
        print("\n⚡ API PERFORMANCE:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check data freshness
            cursor.execute("""
                SELECT 
                    (julianday('now') - julianday(MAX(created_at))) * 24 * 60 as minutes_ago
                FROM vwap_data
            """)
            
            vwap_freshness = cursor.fetchone()
            if vwap_freshness and vwap_freshness[0]:
                minutes_ago = int(vwap_freshness[0])
                if minutes_ago < 1:
                    print(f"  🟢 VWAP Data: Fresh (< 1 minute)")
                elif minutes_ago < 5:
                    print(f"  🟡 VWAP Data: Recent ({minutes_ago} minutes)")
                else:
                    print(f"  🔴 VWAP Data: Stale ({minutes_ago} minutes)")
            
            # Check data consistency
            cursor.execute("""
                SELECT COUNT(*) FROM vwap_data 
                WHERE created_at > datetime('now', '-1 minute')
            """)
            
            recent_vwap = cursor.fetchone()[0]
            cursor.execute("""
                SELECT COUNT(*) FROM sma_data 
                WHERE created_at > datetime('now', '-1 minute')
            """)
            
            recent_sma = cursor.fetchone()[0]
            
            print(f"  📊 Recent Activity (last minute):")
            print(f"    VWAP Calls: {recent_vwap}")
            print(f"    SMA Calls: {recent_sma}")
            
            # Calculate call rate
            if recent_vwap > 0 and recent_sma > 0:
                print(f"  📡 Call Rate: {recent_vwap + recent_sma} calls/minute")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_error_tracking(self):
        """Display API error tracking"""
        print("\n🚨 ERROR TRACKING:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check for data gaps
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_gaps,
                    MAX(gap_minutes) as max_gap
                FROM (
                    SELECT 
                        (julianday(next_time) - julianday(created_at)) * 24 * 60 as gap_minutes
                    FROM (
                        SELECT 
                            created_at,
                            LEAD(created_at) OVER (ORDER BY created_at) as next_time
                        FROM vwap_data
                    ) gaps
                    WHERE gap_minutes > 2  -- Gaps larger than 2 minutes
                )
            """)
            
            gap_result = cursor.fetchone()
            if gap_result and gap_result[0]:
                print(f"  ⚠️  Data Gaps: {gap_result[0]} gaps detected")
                if gap_result[1]:
                    print(f"    Largest Gap: {gap_result[1]:.1f} minutes")
            else:
                print(f"  ✅ Data Continuity: Good (no significant gaps)")
            
            # Check for missing data
            cursor.execute("""
                SELECT 
                    COUNT(*) as missing_vwap,
                    COUNT(*) as missing_sma
                FROM (
                    SELECT v.created_at as vwap_time, s.created_at as sma_time
                    FROM vwap_data v
                    LEFT JOIN sma_data s ON v.created_at = s.created_at
                    WHERE s.created_at IS NULL
                )
            """)
            
            missing_result = cursor.fetchone()
            if missing_result and missing_result[0] > 0:
                print(f"  ⚠️  Missing Data: {missing_result[0]} VWAP records without SMA")
            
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
    
    def _get_time_ago_str(self, timestamp_str) -> str:
        """Get formatted time ago from timestamp string"""
        if not timestamp_str:
            return "N/A"
        
        try:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            time_diff = datetime.now() - timestamp
            
            if time_diff.seconds < 60:
                return f"{time_diff.seconds}s ago"
            elif time_diff.seconds < 3600:
                return f"{time_diff.seconds // 60}m ago"
            else:
                return f"{time_diff.seconds // 3600}h ago"
        except:
            return "Invalid timestamp"

def main():
    """Main entry point for Polygon API monitor"""
    monitor = PolygonAPIMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
