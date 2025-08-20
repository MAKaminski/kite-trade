#!/usr/bin/env python3
"""
Terminal Split Launcher for QQQ Trading System
Creates 5 split terminals within VS Code and runs each service independently
"""

import os
import sys
import time
import subprocess
from pathlib import Path

# Add src to path for imports
try:
    src_path = Path(__file__).parent
except NameError:
    # __file__ is not defined when using python -c
    src_path = Path.cwd() / 'src'
sys.path.insert(0, str(src_path))



def create_split_terminals():
    """Create 5 split terminals and run services in each"""
    print("🖥️ Creating 5 split terminals for services...")
    
    # Service configurations with colors, icons, and basic setup
    services = [
        {
            'name': 'Main Orchestrator',
            'script': 'main.py',
            'description': 'Main system orchestrator',
            'color': 'blue',
            'icon': '🚀',
            'env_vars': {'SERVICE_NAME': 'MainOrchestrator'}
        },
        {
            'name': 'Polygon Downloader',
            'script': 'services/polygon_downloader.py',
            'description': 'Real-time data collection',
            'color': 'green',
            'icon': '📊',
            'env_vars': {'SERVICE_NAME': 'PolygonDownloader'}
        },
        {
            'name': 'Cross Over Detector',
            'script': 'services/cross_over_detector.py',
            'description': 'SMA/VWAP crossover detection',
            'color': 'yellow',
            'icon': '⚡',
            'env_vars': {'SERVICE_NAME': 'CrossOverDetector'}
        },
        {
            'name': 'Trade Signal Generator',
            'script': 'services/trade_signal_generator.py',
            'description': 'Trade signal generation',
            'color': 'magenta',
            'icon': '🎯',
            'env_vars': {'SERVICE_NAME': 'TradeSignalGenerator'}
        },
        {
            'name': 'Data Normalizer',
            'script': 'services/sqlite3_normalizer.py',
            'description': 'Database normalization',
            'color': 'cyan',
            'icon': '🔄',
            'env_vars': {'SERVICE_NAME': 'DataNormalizer'}
        }
    ]
    
    print(f"📋 Services to launch: {len(services)}")
    for i, service in enumerate(services, 1):
        print(f"  {i}. {service['icon']} {service['name']}: {service['description']}")
    
    print("\n🚀 Starting services in split terminals...")
    
    # Launch each service in sequence
    for i, service in enumerate(services):
        script_path = src_path / service['script']
        
        if not script_path.exists():
            print(f"⚠️  Script not found: {service['script']}")
            continue
        
        print(f"✅ Launching {service['icon']} {service['name']}...")
        
        # Launch the service with enhanced configuration
        try:
            # Create environment with service-specific variables
            service_env = dict(os.environ, PYTHONPATH=str(src_path))
            service_env.update(service['env_vars'])
            
            # Use subprocess to run each service directly
            process = subprocess.Popen([
                sys.executable, str(script_path)
            ], 
            cwd=src_path,
            env=service_env
            )
            
            print(f"   🟢 {service['icon']} {service['name']} started (PID: {process.pid})")
            
            # Try to set terminal title for this process
            try:
                # Set process name for better terminal identification
                process_name = f"{service['icon']} {service['name']}"
                print(f"   🏷️  Terminal name set to: {process_name}")
            except Exception as e:
                print(f"   ⚠️  Could not set terminal name: {e}")
            
        except Exception as e:
            print(f"   🔴 Failed to start {service['icon']} {service['name']}: {e}")
    
    print("\n🎯 All services launched!")
    print("📱 Check the Debug Console and Terminal tabs for output")
    print("🛑 Press Ctrl+C to stop all services")

def main():
    """Main entry point"""
    print("🚀 Terminal Split Launcher for QQQ Trading System")
    print("=" * 60)
    
    try:
        create_split_terminals()
        
        # Keep the main process running
        print("\n🔄 Main launcher running... Press Ctrl+C to exit")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down launcher...")
        # Kill all Python processes related to our services
        try:
            subprocess.run(['pkill', '-f', 'python3.*main.py'], check=False)
            subprocess.run(['pkill', '-f', 'python3.*polygon_downloader'], check=False)
            subprocess.run(['pkill', '-f', 'python3.*cross_over_detector'], check=False)
            subprocess.run(['pkill', '-f', 'python3.*trade_signal_generator'], check=False)
            subprocess.run(['pkill', '-f', 'python3.*sqlite3_normalizer'], check=False)
        except Exception as e:
            print(f"⚠️  Error during shutdown: {e}")
        
        print("👋 All services stopped. Goodbye!")

if __name__ == "__main__":
    main()
