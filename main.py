#!/usr/bin/env python3
"""
QQQ Trading System - Main Entry Point
Run this file to start the trading system
"""

import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the main orchestrator
from main import QQQTradingOrchestrator

def main():
    """Main entry point for the trading system"""
    try:
        # Create and run the orchestrator
        orchestrator = QQQTradingOrchestrator()
        
        # Run the main loop
        print("🚀 Starting QQQ Trading System main loop...")
        orchestrator.run_continuous_monitoring()
        
    except KeyboardInterrupt:
        print("\n🛑 Trading system stopped by user")
    except Exception as e:
        print(f"✗ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
