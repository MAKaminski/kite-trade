#!/usr/bin/env python3
"""
VS Code Compatible Launcher for QQQ Trading System
Simulates multiple terminals within VS Code's integrated terminal
"""

import os
import sys
import time
import threading
from pathlib import Path

# Import constants
from settings import (
    TICKER,
    DATABASE_PATH,
    DEFAULT_EXECUTION_MODE
)

class VSCodeLauncher:
    """Launches QQQ Trading System in VS Code compatible mode"""
    
    def __init__(self):
        self.base_path = Path(__file__).parent.parent  # Go up one level to src/
        self.running = True
        
        # Service configurations
        self.services = {
            'main': {
                'script': 'main.py',
                'description': 'Main system orchestrator and data flow'
            },
            'monitor': {
                'script': 'monitors/standalone_monitor.py',
                'description': 'Real-time service monitoring dashboard'
            },
            'polygon': {
                'script': 'monitors/polygon_monitor.py',
                'description': 'Polygon.io API calls and responses'
            },
            'database': {
                'script': 'monitors/database_monitor.py',
                'description': 'Database operations and storage'
            },
            'signals': {
                'script': 'trading/signals_monitor.py',
                'description': 'Cross detection and trade signals'
            }
        }
    
    def launch_vscode_mode(self):
        """Launch in VS Code compatible mode"""
        print("🚀 QQQ Trading System - VS Code Launch Mode")
        print("=" * 80)
        print("This mode simulates multiple terminals within VS Code")
        print("Each service will run in its own thread with clear separation")
        print("=" * 80)
        
        # Show available services
        print("\n📋 Available Services:")
        for i, (service_name, config) in enumerate(self.services.items(), 1):
            print(f"  {i}. 🖥️  {service_name.upper()}: {config['description']}")
        
        print("\n🎯 Launch Options:")
        print("  1. Launch Main Orchestrator Only")
        print("  2. Launch All Services (Multi-threaded)")
        print("  3. Launch Individual Service")
        print("  4. Exit")
        
        while self.running:
            try:
                choice = input("\nSelect option (1-4): ").strip()
                
                if choice == "1":
                    self._launch_main_only()
                elif choice == "2":
                    self._launch_all_services()
                elif choice == "3":
                    self._launch_individual_service()
                elif choice == "4":
                    print("👋 Goodbye!")
                    self.running = False
                else:
                    print("❌ Invalid choice. Please select 1-4.")
                    
            except KeyboardInterrupt:
                print("\n🛑 Interrupted by user")
                self.running = False
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def _launch_main_only(self):
        """Launch only the main orchestrator"""
        print("\n🚀 Launching Main Orchestrator...")
        print("=" * 60)
        
        try:
            # Import and run main orchestrator
            sys.path.insert(0, str(self.base_path))
            from main import main
            main()
        except Exception as e:
            print(f"❌ Failed to launch main orchestrator: {e}")
    
    def _launch_all_services(self):
        """Launch all services in separate threads"""
        print("\n🚀 Launching All Services (Multi-threaded)...")
        print("=" * 60)
        
        threads = []
        
        try:
            # Launch main orchestrator in main thread
            print("🔄 Starting Main Orchestrator...")
            main_thread = threading.Thread(target=self._run_main_orchestrator, name="MainOrchestrator")
            main_thread.daemon = True
            main_thread.start()
            threads.append(main_thread)
            
            # Launch monitors in separate threads
            for service_name, config in self.services.items():
                if service_name != 'main':
                    print(f"🔄 Starting {service_name.upper()}...")
                    thread = threading.Thread(
                        target=self._run_service, 
                        args=(service_name, config),
                        name=f"{service_name.capitalize()}Monitor"
                    )
                    thread.daemon = True
                    thread.start()
                    threads.append(thread)
                    time.sleep(0.5)  # Small delay between launches
            
            print(f"\n✅ All services launched! ({len(threads)} threads running)")
            print("📊 Service Status:")
            for thread in threads:
                print(f"  🧵 {thread.name}: {'Alive' if thread.is_alive() else 'Stopped'}")
            
            print("\n🛑 Press Ctrl+C to stop all services")
            
            # Wait for all threads
            try:
                while any(t.is_alive() for t in threads):
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Stopping all services...")
                self.running = False
                
        except Exception as e:
            print(f"❌ Error launching services: {e}")
    
    def _launch_individual_service(self):
        """Launch a specific service"""
        print("\n🎯 Launch Individual Service")
        print("=" * 40)
        
        # Show services
        for i, (service_name, config) in enumerate(self.services.items(), 1):
            print(f"  {i}. {service_name.upper()}: {config['description']}")
        
        try:
            choice = input("\nSelect service number: ").strip()
            service_index = int(choice) - 1
            
            if 0 <= service_index < len(self.services):
                service_name = list(self.services.keys())[service_index]
                config = self.services[service_name]
                
                print(f"\n🚀 Launching {service_name.upper()}...")
                self._run_service(service_name, config)
            else:
                print("❌ Invalid service number")
                
        except (ValueError, IndexError):
            print("❌ Invalid selection")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def _run_main_orchestrator(self):
        """Run the main orchestrator"""
        try:
            sys.path.insert(0, str(self.base_path))
            from main import main
            main()
        except Exception as e:
            print(f"❌ Main orchestrator error: {e}")
    
    def _run_service(self, service_name: str, config: dict):
        """Run a specific service"""
        try:
            script_path = self.base_path / config['script']
            
            if not script_path.exists():
                print(f"❌ Script not found: {config['script']}")
                return
            
            # Import and run the service
            sys.path.insert(0, str(self.base_path))
            
            if service_name == 'monitor':
                from monitors.standalone_monitor import StandaloneMonitor
                service = StandaloneMonitor()
            elif service_name == 'polygon':
                from monitors.polygon_monitor import PolygonAPIMonitor
                service = PolygonAPIMonitor()
            elif service_name == 'database':
                from monitors.database_monitor import DatabaseMonitor
                service = DatabaseMonitor()
            elif service_name == 'signals':
                from trading.signals_monitor import TradeSignalsMonitor
                service = TradeSignalsMonitor()
            else:
                print(f"❌ Unknown service: {service_name}")
                return
            
            print(f"✅ {service_name.upper()} started successfully")
            service.start_monitoring()
            
        except Exception as e:
            print(f"❌ Failed to run {service_name}: {e}")

def main():
    """Main entry point for VS Code launcher"""
    launcher = VSCodeLauncher()
    launcher.launch_vscode_mode()

if __name__ == "__main__":
    main()
