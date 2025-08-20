#!/usr/bin/env python3
"""
QQQ Trading System - Main Orchestrator
Coordinates all services for continuous data collection and analysis
"""

import os
import time
from datetime import datetime
import pytz

# Add src directory to path for direct execution
import sys
import os
src_dir = os.path.dirname(os.path.abspath(__file__))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import configuration
from settings import *

# Import services
from services.polygon_downloader import PolygonDownloader
from services.sqlite3_normalizer import Sqlite3Normalizer
from services.cross_over_detector import CrossOverDetector
from services.trade_signal_generator import TradeSignalGenerator
from monitors.service_monitor import ServiceMonitor
from utils.grafana_logger import get_logger

################################################################################################
# UTILITY FUNCTIONS
################################################################################################
def convert_timestamp_to_est(timestamp):
    """Convert timestamp to EST HH:MM:SS format"""
    try:
        # Convert nanoseconds to seconds if needed
        if timestamp > 1e15:  # If it's in nanoseconds
            timestamp = timestamp / 1e9
        elif timestamp > 1e12:  # If it's in milliseconds
            timestamp = timestamp / 1000
        
        # Convert to datetime
        dt = datetime.fromtimestamp(timestamp)
        
        # Convert to EST timezone
        est = pytz.timezone('US/Eastern')
        dt_est = dt.astimezone(est)
        
        # Format as HH:MM:SS
        return dt_est.strftime('%H:%M:%S')
        
    except Exception as e:
        print(f"✗ Timestamp conversion error: {e}")
        return str(timestamp)

################################################################################################
# MAIN ORCHESTRATOR
################################################################################################
class QQQTradingOrchestrator:
    """Main orchestrator for QQQ trading system"""
    
    def __init__(self):
        """Initialize all services"""
        print("🚀 Initializing QQQ Trading System...")
        print("✓ Environment configuration validated successfully")
        
        # Initialize Grafana logger
        self.logger = get_logger("QQQTradingSystem")
        self.logger.info("🚀 QQQ Trading System starting up", extra_data={
            "version": "1.0.0",
            "environment": os.getenv('ENVIRONMENT', 'development'),
            "ticker": TICKER
        })
        
        # Initialize service monitor first
        self.monitor = ServiceMonitor(DEFAULT_LOG_LEVEL)
        
        # Initialize services
        self.downloader = PolygonDownloader(POLYGON_API_KEY)
        self.normalizer = Sqlite3Normalizer(DATABASE_PATH)
        self.cross_detector = CrossOverDetector(DATABASE_PATH)
        self.signal_generator = TradeSignalGenerator(DATABASE_PATH)
        
        # Register all services with monitor
        self.monitor.register_service("PolygonDownloader", self.downloader)
        self.monitor.register_service("Sqlite3Normalizer", self.normalizer)
        self.monitor.register_service("CrossOverDetector", self.cross_detector)
        self.monitor.register_service("TradeSignalGenerator", self.signal_generator)
        
        # Initialize counters and state
        self.cycle_count = 0
        self.consecutive_errors = 0
        self.start_time = datetime.now()
        
        print("✓ All services initialized successfully")
        
        # Start monitoring
        self.monitor.start_monitoring()
    
    def run_data_collection_cycle(self):
        """Run one complete data collection and analysis cycle"""
        cycle_start_time = time.time()
        
        try:
            # Step 1: Download data from Polygon
            vwap_start_time = time.time()
            vwap_data = self.downloader.get_vwap_data(TICKER)
            vwap_response_time = time.time() - vwap_start_time
            
            if vwap_data:
                self.monitor.record_service_call("PolygonDownloader", True, vwap_response_time)
                self.logger.api_call("/polygon/vwap", "GET", 200, vwap_response_time, extra_data={
                    "ticker": TICKER,
                    "data_points": len(vwap_data) if hasattr(vwap_data, '__len__') else 1
                })
            else:
                self.monitor.record_service_call("PolygonDownloader", False, vwap_response_time, "No VWAP data")
                self.logger.api_call("/polygon/vwap", "GET", 404, vwap_response_time, extra_data={
                    "ticker": TICKER,
                    "error": "No VWAP data"
                })
            
            sma_start_time = time.time()
            sma_data = self.downloader.get_sma_data(TICKER, SMA_WINDOW, TIMESPAN)
            sma_response_time = time.time() - sma_start_time
            
            if sma_data:
                self.monitor.record_service_call("PolygonDownloader", True, sma_response_time)
            else:
                self.monitor.record_service_call("PolygonDownloader", False, sma_response_time, "No SMA data")
            
            if vwap_data and sma_data:
                vwap_value, vwap_timestamp = vwap_data
                sma_value, sma_timestamp = sma_data
                
                # Step 2: Save raw data to database
                normalizer_start_time = time.time()
                self.normalizer.save_vwap_data(vwap_value, vwap_timestamp)
                self.normalizer.save_sma_data(sma_value, sma_timestamp)
                normalizer_time = time.time() - normalizer_start_time
                self.monitor.record_service_call("Sqlite3Normalizer", True, normalizer_time)
                
                # Step 3: Normalize and stream data
                self.normalizer.backfill_normalized_data()
                self.normalizer.stream_normalized_data(sma_value, vwap_value)
                
                # Step 4: Detect cross overs
                cross_detector_start_time = time.time()
                cross_status = self.cross_detector.detect_cross_over()
                cross_detector_time = time.time() - cross_detector_start_time
                self.monitor.record_service_call("CrossOverDetector", True, cross_detector_time)
                
                # Step 5: Generate trade signals if cross detected
                if cross_status == 1:
                    signal_start_time = time.time()
                    trade_signal = self.signal_generator.generate_trade_signal(cross_status)
                    signal_time = time.time() - signal_start_time
                    self.monitor.record_service_call("TradeSignalGenerator", True, signal_time)
                
                # Reset error count on success
                self.consecutive_errors = 0
                return True
            else:
                print("✗ Failed to collect data")
                self.consecutive_errors += 1
                return False
                
        except Exception as e:
            error_msg = str(e)
            print(f"✗ Data collection cycle error: {error_msg}")
            self.consecutive_errors += 1
            
            # Record error in monitor
            cycle_time = time.time() - cycle_start_time
            self.monitor.record_service_call("PolygonDownloader", False, cycle_time, error_msg)
            return False
    
    def run_continuous_monitoring(self):
        """Run continuous monitoring with automatic error handling"""
        print(f"🚀 Starting continuous monitoring")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                self.cycle_count += 1
                current_time = datetime.now()
                elapsed = (current_time - self.start_time).total_seconds()
                
                # Check for fatal error threshold
                if self.consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                    print(f"💥 Too many consecutive errors ({self.consecutive_errors})")
                    print(f"🔄 Restarting in {FATAL_ERROR_RESTART_DELAY} seconds...")
                    time.sleep(FATAL_ERROR_RESTART_DELAY)
                    self.consecutive_errors = 0
                    continue
                
                # Run data collection cycle
                success = self.run_data_collection_cycle()
                
                if success:
                    print(f"✓ Cycle {self.cycle_count} | Elapsed: {elapsed/60:.1f}min")
                else:
                    print(f"✗ Cycle {self.cycle_count} failed | Errors: {self.consecutive_errors}")
                
                # Minimal delay for continuous mode
                time.sleep(CONTINUOUS_INTERVAL)
                    
        except KeyboardInterrupt:
            self._handle_shutdown()
            
        except Exception as e:
            print(f"\n💥 Fatal error: {e}")
            print(f"🔄 Restarting in {FATAL_ERROR_RESTART_DELAY} seconds...")
            time.sleep(FATAL_ERROR_RESTART_DELAY)
            self.run_continuous_monitoring()
    
    def _handle_shutdown(self):
        """Handle graceful shutdown"""
        print(f"\n\n🛑 Monitoring stopped by user")
        print(f"📊 Total cycles completed: {self.cycle_count}")
        elapsed = (datetime.now() - self.start_time).total_seconds()
        print(f"⏱️  Total runtime: {elapsed/60:.1f} minutes")
        
        # Stop monitoring and export final health report
        self.monitor.stop_monitoring()
        self.monitor.export_health_report()
        
        print("👋 Goodbye!")

################################################################################################
# MAIN EXECUTION
################################################################################################
def main():
    """Main entry point - automatically launches continuous monitoring"""
    # Clear screen
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("🚀 QQQ Trading System - Main Orchestrator (Debug Mode)")
    print("=" * 65)
    print(f"🎯 Mode: {DEFAULT_EXECUTION_MODE.upper()}")
    print(f"📊 Ticker: {TICKER}")
    print(f"💾 Database: {DATABASE_PATH}")
    print(f"⏱️  Continuous Interval: {CONTINUOUS_INTERVAL}s")
    print("=" * 65)
    
    # Initialize orchestrator
    print("🔧 Initializing system components...")
    orchestrator = QQQTradingOrchestrator()
    print("✅ System initialized successfully!")
    
    print("\n🔄 Starting continuous monitoring...")
    print("📋 Press Ctrl+C to stop monitoring")
    print("-" * 65)
    
    # Automatically launch continuous monitoring
    orchestrator.run_continuous_monitoring()

if __name__ == "__main__":
    main()