#!/usr/bin/env python3
"""
Multi-Terminal Launcher for QQQ Trading System
Automatically launches 5 debug terminals for each core service
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

# Import constants
from settings.constants import (
    TICKER,
    DATABASE_PATH,
    DEFAULT_EXECUTION_MODE
)

class MultiTerminalLauncher:
    """Automatically launches QQQ Trading System in 5 debug terminals"""
    
    def __init__(self):
        self.processes = {}
        self.terminals = {}
        self.base_path = Path(__file__).parent.parent  # Go up one level to src/
        
        # 5 Core Service Terminal Configurations
        self.terminal_configs = {
            'main_orchestrator': {
                'title': f'{TICKER} Trading - Main Orchestrator',
                'script': 'main.py',
                'description': 'Main system orchestrator and data flow coordinator'
            },
            'polygon_service': {
                'title': f'{TICKER} Trading - Polygon Data Service',
                'script': 'services/polygon_downloader.py',
                'description': 'Real-time Polygon.io API data collection'
            },
            'cross_detector': {
                'title': f'{TICKER} Trading - Cross Detection Service',
                'script': 'services/cross_over_detector.py',
                'description': 'SMA/VWAP crossover detection engine'
            },
            'signal_generator': {
                'title': f'{TICKER} Trading - Signal Generator',
                'script': 'services/trade_signal_generator.py',
                'description': 'Trade signal generation and management'
            },
            'data_normalizer': {
                'title': f'{TICKER} Trading - Data Normalizer',
                'script': 'services/sqlite3_normalizer.py',
                'description': 'Database normalization and data processing'
            }
        }
    
    def launch_all_terminals(self):
        """Automatically launch all 5 service terminals"""
        print("🚀 Auto-Launching QQQ Trading System in 5 Debug Terminals")
        print("=" * 70)
        
        # Launch each terminal automatically
        for service_name, config in self.terminal_configs.items():
            self._launch_terminal(service_name, config)
            time.sleep(0.3)  # Quick delay between launches
        
        print("\n✅ All 5 debug terminals launched successfully!")
        print("📋 Service Terminal Overview:")
        for service_name, config in self.terminal_configs.items():
            print(f"  🖥️  {service_name.replace('_', ' ').title()}: {config['description']}")
        
        print("\n🔄 Services are now running in debug mode")
        print("🛑 Press Ctrl+C to close all terminals")
        
        # Wait for user to stop
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self._shutdown_all_terminals()
    
    def _launch_terminal(self, service_name: str, config: dict):
        """Launch a single debug terminal for a service"""
        try:
            script_path = self.base_path / config['script']
            
            if not script_path.exists():
                print(f"⚠️  Script not found: {config['script']}")
                return
            
            # Determine terminal command based on OS
            if sys.platform == "darwin":  # macOS
                script_name = config['script']
                cmd = [
                    'osascript', '-e',
                    f'tell application "Terminal" to do script "cd {self.base_path} && python3 {script_name}"'
                ]
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
            elif sys.platform.startswith("linux"):  # Linux
                cmd = [
                    'gnome-terminal', '--title', config['title'],
                    '--', 'bash', '-c', f'cd {self.base_path} && python3 {config["script"]}; exec bash'
                ]
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
            elif sys.platform == "win32":  # Windows
                cmd = [
                    'start', 'cmd', '/k', 'title', config['title'],
                    '&&', 'cd', str(self.base_path), '&&', 'python', config['script']
                ]
                subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            print(f"✅ Launched {service_name} debug terminal: {config['title']}")
            
        except Exception as e:
            print(f"❌ Failed to launch {service_name} debug terminal: {e}")
    
    def _shutdown_all_terminals(self):
        """Gracefully shutdown all debug terminals"""
        print("\n🛑 Shutting down all debug terminals...")
        
        # Kill all Python processes related to our services
        try:
            if sys.platform == "darwin":  # macOS
                subprocess.run(['pkill', '-f', 'python3.*main.py'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*polygon_downloader'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*cross_over_detector'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*trade_signal_generator'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*sqlite3_normalizer'], check=False)
            elif sys.platform.startswith("linux"):  # Linux
                subprocess.run(['pkill', '-f', 'python3.*main.py'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*polygon_downloader'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*cross_over_detector'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*trade_signal_generator'], check=False)
                subprocess.run(['pkill', '-f', 'python3.*sqlite3_normalizer'], check=False)
            elif sys.platform == "win32":  # Windows
                subprocess.run(['taskkill', '/f', '/im', 'python.exe'], check=False)
        except Exception as e:
            print(f"⚠️  Error during shutdown: {e}")
        
        print("👋 All debug terminals closed. Goodbye!")

def main():
    """Main entry point - automatically launches all debug terminals"""
    launcher = MultiTerminalLauncher()
    launcher.launch_all_terminals()

if __name__ == "__main__":
    main()
