#!/usr/bin/env python3
"""
Simple Log Viewer for Kite-Trade System
Monitor multiple services in real-time without external dependencies
"""

import os
import sys
import time
import json
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

class LogViewer:
    """Real-time log viewer for multiple services"""
    
    def __init__(self):
        self.logs_dir = Path.cwd() / 'logs'
        self.services = {}
        self.running = False
        self.log_files = {}
        
        # Service colors for terminal output
        self.colors = {
            'main_orchestrator': '\033[94m',  # Blue
            'polygon_downloader': '\033[92m',  # Green
            'cross_over_detector': '\033[93m',  # Yellow
            'trade_signal_generator': '\033[95m',  # Magenta
            'data_normalizer': '\033[96m',  # Cyan
            'default': '\033[0m'  # Reset
        }
        
        self.reset_color = '\033[0m'
    
    def discover_services(self):
        """Discover available log files"""
        if not self.logs_dir.exists():
            print(f"❌ Logs directory not found: {self.logs_dir}")
            return
        
        log_files = list(self.logs_dir.glob("*.log"))
        
        if not log_files:
            print(f"📁 No log files found in {self.logs_dir}")
            print("   Start some services to generate logs")
            return
        
        print(f"🔍 Found {len(log_files)} service log files:")
        for log_file in log_files:
            service_name = log_file.stem.replace('_', ' ').title()
            self.log_files[service_name] = log_file
            print(f"   📄 {service_name}: {log_file.name}")
        
        return bool(log_files)
    
    def get_service_color(self, service_name: str) -> str:
        """Get color code for a service"""
        key = service_name.lower().replace(' ', '_')
        return self.colors.get(key, self.colors['default'])
    
    def parse_log_line(self, line: str) -> Optional[Dict]:
        """Parse a log line and extract metadata"""
        try:
            if ' | ' in line:
                message, metadata_str = line.split(' | ', 1)
                metadata = json.loads(metadata_str)
                return {
                    'message': message.strip(),
                    'metadata': metadata
                }
            else:
                # Fallback for non-structured logs
                return {
                    'message': line.strip(),
                    'metadata': {'timestamp': datetime.now().isoformat()}
                }
        except Exception:
            return None
    
    def format_log_entry(self, service_name: str, log_data: Dict) -> str:
        """Format a log entry for display"""
        color = self.get_service_color(service_name)
        timestamp = log_data['metadata'].get('timestamp', 'unknown')
        level = log_data['metadata'].get('level', 'INFO')
        message = log_data['message']
        
        # Format timestamp
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            formatted_time = dt.strftime('%H:%M:%S')
        except:
            formatted_time = timestamp[:8] if len(timestamp) >= 8 else timestamp
        
        return f"{color}[{formatted_time}] {service_name} ({level}): {message}{self.reset_color}"
    
    def monitor_service(self, service_name: str, log_file: Path):
        """Monitor a single service log file"""
        print(f"👀 Monitoring {service_name}...")
        
        # Track file position
        position = 0
        
        while self.running:
            try:
                if log_file.exists():
                    with open(log_file, 'r') as f:
                        f.seek(position)
                        new_lines = f.readlines()
                        position = f.tell()
                        
                        for line in new_lines:
                            if line.strip():
                                log_data = self.parse_log_line(line)
                                if log_data:
                                    formatted_line = self.format_log_entry(service_name, log_data)
                                    print(formatted_line)
                
                time.sleep(0.1)  # Small delay to prevent excessive CPU usage
                
            except Exception as e:
                print(f"❌ Error monitoring {service_name}: {e}")
                break
    
    def start_monitoring(self):
        """Start monitoring all services"""
        if not self.discover_services():
            return
        
        self.running = True
        print(f"\n🚀 Starting log monitoring for {len(self.log_files)} services...")
        print("📊 Press Ctrl+C to stop monitoring")
        print("=" * 80)
        
        # Start monitoring threads for each service
        threads = []
        for service_name, log_file in self.log_files.items():
            thread = threading.Thread(
                target=self.monitor_service,
                args=(service_name, log_file),
                daemon=True
            )
            thread.start()
            threads.append(thread)
        
        try:
            # Keep main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping log monitoring...")
            self.running = False
            
            # Wait for threads to finish
            for thread in threads:
                thread.join(timeout=1)
            
            print("👋 Log monitoring stopped")

def main():
    """Main entry point"""
    print("📊 Kite-Trade Log Viewer")
    print("=" * 40)
    
    viewer = LogViewer()
    viewer.start_monitoring()

if __name__ == "__main__":
    main()
