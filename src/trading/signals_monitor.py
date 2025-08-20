#!/usr/bin/env python3
"""
Trade Signals Monitor
Focused terminal for monitoring cross detection and trade signals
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

class TradeSignalsMonitor:
    """Focused monitor for trade signals and cross detection"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.monitoring_active = True
        self.start_time = datetime.now()
        
    def start_monitoring(self):
        """Start the trade signals monitoring"""
        print("🎯 QQQ Trading System - Trade Signals Monitor")
        print("=" * 80)
        
        try:
            while self.monitoring_active:
                self._display_signals_dashboard()
                time.sleep(2)  # Update every 2 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Trade signals monitor stopped by user")
        except Exception as e:
            print(f"✗ Trade signals monitor error: {e}")
    
    def _display_signals_dashboard(self):
        """Display the trade signals dashboard"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print("🎯 QQQ Trading System - Trade Signals Monitor")
        print("=" * 80)
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Runtime: {self._get_runtime()}")
        print(f"🎯 Ticker: {TICKER}")
        print("=" * 80)
        
        # Cross Detection Status
        self._display_cross_detection_status()
        
        # Trade Signals
        self._display_trade_signals()
        
        # Market Analysis
        self._display_market_analysis()
        
        # Signal Performance
        self._display_signal_performance()
        
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop monitoring")
    
    def _display_cross_detection_status(self):
        """Display cross detection status"""
        print("\n🔄 CROSS DETECTION STATUS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get latest cross detection
            cursor.execute("""
                SELECT cross_over_status, price_comparison, sma_value, vwap_value, created_at
                FROM cross_over_status
                ORDER BY created_at DESC
                LIMIT 1
            """)
            
            latest_cross = cursor.fetchone()
            if latest_cross:
                status, comparison, sma_val, vwap_val, timestamp = latest_cross
                time_ago = self._get_time_ago_str(timestamp)
                
                if status == 1:
                    print(f"  🔄 CROSS DETECTED: {time_ago}")
                    print(f"    Type: {comparison}")
                    print(f"    SMA: ${sma_val:.2f} | VWAP: ${vwap_val:.2f}")
                    print(f"    🎯 ACTION: Open position on nearest ATM 0DTE Option")
                else:
                    print(f"  ➖ No Cross: {time_ago}")
                    print(f"    Status: {comparison}")
                    print(f"    SMA: ${sma_val:.2f} | VWAP: ${vwap_val:.2f}")
            else:
                print(f"  ⏳ Waiting for cross detection data...")
            
            # Get cross detection statistics
            cursor.execute("SELECT COUNT(*) FROM cross_over_status WHERE cross_over_status = 1")
            total_crosses = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM cross_over_status 
                WHERE cross_over_status = 1 
                AND created_at > datetime('now', '-1 hour')
            """)
            recent_crosses = cursor.fetchone()[0]
            
            print(f"  📊 Statistics:")
            print(f"    Total Crosses: {total_crosses}")
            print(f"    Last Hour: {recent_crosses}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_trade_signals(self):
        """Display trade signals"""
        print("\n🎯 TRADE SIGNALS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get open trade signals
            cursor.execute("""
                SELECT signal_type, action, sma_value, vwap_value, entry_time, status
                FROM trade_signals
                ORDER BY entry_time DESC
                LIMIT 5
            """)
            
            signals = cursor.fetchall()
            if signals:
                print(f"  📋 Recent Trade Signals:")
                for i, (signal_type, action, sma_val, vwap_val, entry_time, status) in enumerate(signals, 1):
                    time_ago = self._get_time_ago_str(entry_time)
                    status_icon = "🟢" if status == "OPEN" else "🔴"
                    print(f"    {i}. {status_icon} {signal_type}")
                    print(f"       Action: {action}")
                    print(f"       Entry: SMA=${sma_val:.2f}, VWAP=${vwap_val:.2f}")
                    print(f"       Time: {time_ago}")
                    print(f"       Status: {status}")
                    print()
            else:
                print(f"  ⏳ No trade signals generated yet...")
            
            # Get signal statistics
            cursor.execute("SELECT COUNT(*) FROM trade_signals WHERE status = 'OPEN'")
            open_signals = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM trade_signals WHERE status = 'CLOSED'")
            closed_signals = cursor.fetchone()[0]
            
            print(f"  📊 Signal Summary:")
            print(f"    Open Signals: {open_signals}")
            print(f"    Closed Signals: {closed_signals}")
            print(f"    Total Signals: {open_signals + closed_signals}")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_market_analysis(self):
        """Display market analysis"""
        print("\n📊 MARKET ANALYSIS:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current market position
            cursor.execute("""
                SELECT sma_value, vwap_value, created_at
                FROM normalized_data
                ORDER BY created_at DESC
                LIMIT 1
            """)
            
            current_market = cursor.fetchone()
            if current_market:
                sma_val, vwap_val, timestamp = current_market
                time_ago = self._get_time_ago_str(timestamp)
                
                # Determine market position
                if sma_val > vwap_val:
                    position = "🟢 BULLISH"
                    spread = sma_val - vwap_val
                    spread_pct = (spread / vwap_val) * 100
                else:
                    position = "🔴 BEARISH"
                    spread = vwap_val - sma_val
                    spread_pct = (spread / vwap_val) * 100
                
                print(f"  📈 Current Market Position: {position}")
                print(f"    SMA: ${sma_val:.2f} | VWAP: ${vwap_val:.2f}")
                print(f"    Spread: ${spread:.2f} ({spread_pct:.2f}%)")
                print(f"    Last Update: {time_ago}")
                
                # Market trend analysis
                cursor.execute("""
                    SELECT sma_value, vwap_value, created_at
                    FROM normalized_data
                    ORDER BY created_at DESC
                    LIMIT 10
                """)
                
                trend_data = cursor.fetchall()
                if len(trend_data) >= 2:
                    current_sma, current_vwap = trend_data[0][:2]
                    previous_sma, previous_vwap = trend_data[1][:2]
                    
                    sma_change = current_sma - previous_sma
                    vwap_change = current_vwap - previous_vwap
                    
                    print(f"  📊 Trend Analysis:")
                    print(f"    SMA Change: {sma_change:+.2f}")
                    print(f"    VWAP Change: {vwap_change:+.2f}")
                    
                    if sma_change > 0 and vwap_change > 0:
                        print(f"    🟢 Trend: Both indicators rising")
                    elif sma_change < 0 and vwap_change < 0:
                        print(f"    🔴 Trend: Both indicators falling")
                    else:
                        print(f"    🟡 Trend: Mixed signals")
            
            conn.close()
            
        except Exception as e:
            print(f"  Error: {e}")
    
    def _display_signal_performance(self):
        """Display signal performance metrics"""
        print("\n📈 SIGNAL PERFORMANCE:")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get signal timing analysis
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_signals,
                    AVG((julianday(entry_time) - julianday(created_at)) * 24 * 60) as avg_delay_minutes
                FROM trade_signals t
                JOIN cross_over_status c ON t.entry_time = c.created_at
                WHERE t.status = 'OPEN'
            """)
            
            timing_result = cursor.fetchone()
            if timing_result and timing_result[0] > 0:
                total_signals = timing_result[0]
                avg_delay = timing_result[1] if timing_result[1] else 0
                
                print(f"  ⏱️  Signal Timing:")
                print(f"    Total Signals: {total_signals}")
                print(f"    Avg Delay: {avg_delay:.1f} minutes")
                
                if avg_delay < 1:
                    print(f"    🟢 Performance: Excellent (fast response)")
                elif avg_delay < 5:
                    print(f"    🟡 Performance: Good (moderate response)")
                else:
                    print(f"    🔴 Performance: Slow (needs optimization)")
            
            # Get cross detection accuracy
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_crosses,
                    SUM(CASE WHEN cross_over_status = 1 THEN 1 ELSE 0 END) as actual_crosses
                FROM cross_over_status
                WHERE created_at > datetime('now', '-1 hour')
            """)
            
            accuracy_result = cursor.fetchone()
            if accuracy_result and accuracy_result[0] > 0:
                total_crosses = accuracy_result[0]
                actual_crosses = accuracy_result[1]
                accuracy_rate = (actual_crosses / total_crosses) * 100 if total_crosses > 0 else 0
                
                print(f"  🎯 Cross Detection Accuracy:")
                print(f"    Total Detections: {total_crosses}")
                print(f"    Actual Crosses: {actual_crosses}")
                print(f"    Accuracy Rate: {accuracy_rate:.1f}%")
            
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
    """Main entry point for trade signals monitor"""
    monitor = TradeSignalsMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
