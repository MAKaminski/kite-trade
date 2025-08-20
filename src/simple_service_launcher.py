#!/usr/bin/env python3
"""
Simple Service Launcher for Kite-Trade System
Launches services with integrated logging - no external dependencies needed
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from typing import Dict, List

# Add src to path for imports
try:
    src_path = Path(__file__).parent
    sys.path.insert(0, str(src_path))
except NameError:
    src_path = Path.cwd() / 'src'
    sys.path.insert(0, str(src_path))

def get_service_configs() -> Dict[str, Dict]:
    """Get service configurations"""
    return {
        'Main Orchestrator': {
            'script': 'main.py',
            'description': 'Main system orchestrator',
            'color': 'blue',
            'icon': '🚀'
        },
        'Polygon Downloader': {
            'script': 'services/polygon_downloader.py',
            'description': 'Real-time data collection',
            'color': 'green',
            'icon': '📊'
        },
        'Cross Over Detector': {
            'script': 'services/cross_over_detector.py',
            'description': 'SMA/VWAP crossover detection',
            'color': 'yellow',
            'icon': '⚡'
        },
        'Trade Signal Generator': {
            'script': 'services/trade_signal_generator.py',
            'description': 'Trade signal generation',
            'color': 'magenta',
            'icon': '🎯'
        },
        'Data Normalizer': {
            'script': 'services/sqlite3_normalizer.py',
            'description': 'Database normalization',
            'color': 'cyan',
            'icon': '🔄'
        }
    }

def launch_services():
    """Launch all services with integrated logging"""
    services = get_service_configs()
    processes = {}
    
    print("🚀 Simple Service Launcher for Kite-Trade System")
    print("=" * 60)
    print(f"📋 Services to launch: {len(services)}")
    
    # Display service info
    for i, (name, config) in enumerate(services.items(), 1):
        print(f"  {i}. {config['icon']} {name}: {config['description']}")
    
    print("\n🚀 Starting services...")
    
    # Launch each service
    for service_name, config in services.items():
        script_path = src_path / config['script']
        
        if not script_path.exists():
            print(f"⚠️  Script not found: {config['script']}")
            continue
        
        print(f"✅ Launching {config['icon']} {service_name}...")
        
        try:
            # Launch service with proper environment
            env = dict(os.environ)
            env['PYTHONPATH'] = str(src_path)
            env['SERVICE_NAME'] = service_name
            
            process = subprocess.Popen([
                sys.executable, str(script_path)
            ], 
            cwd=src_path,
            env=env
            )
            
            processes[service_name] = process
            print(f"   🟢 {service_name} started (PID: {process.pid})")
            
        except Exception as e:
            print(f"   🔴 Failed to start {service_name}: {e}")
    
    print(f"\n🎯 {len(processes)} services launched successfully!")
    print("📊 Check the logs/ directory for service output")
    print("👀 Use the log viewer to monitor all services:")
    print("   python3 src/utils/log_viewer.py")
    print("\n🛑 Press Ctrl+C to stop all services")
    
    return processes

def monitor_services(processes: Dict[str, subprocess.Popen]):
    """Monitor running services"""
    try:
        while True:
            # Check if any processes have died
            for name, process in list(processes.items()):
                if process.poll() is not None:
                    print(f"⚠️  {name} has stopped (exit code: {process.returncode})")
                    del processes[name]
            
            if not processes:
                print("❌ All services have stopped")
                break
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        stop_services(processes)

def stop_services(processes: Dict[str, subprocess.Popen]):
    """Stop all running services"""
    print("🛑 Stopping all services...")
    
    for name, process in processes.items():
        try:
            print(f"   🛑 Stopping {name}...")
            process.terminate()
            process.wait(timeout=5)
            print(f"   ✅ {name} stopped")
        except subprocess.TimeoutExpired:
            print(f"   ⚠️  {name} didn't stop gracefully, forcing...")
            process.kill()
        except Exception as e:
            print(f"   ❌ Error stopping {name}: {e}")
    
    print("👋 All services stopped")

def main():
    """Main entry point"""
    try:
        # Launch services
        processes = launch_services()
        
        if processes:
            # Monitor services
            monitor_services(processes)
        else:
            print("❌ No services were launched successfully")
            
    except KeyboardInterrupt:
        print("\n👋 Launcher stopped by user")
    except Exception as e:
        print(f"❌ Launcher error: {e}")

if __name__ == "__main__":
    main()
