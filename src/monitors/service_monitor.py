#!/usr/bin/env python3
"""
Service Monitor - Provides comprehensive observability into all running services
"""

import threading
import time
import psutil
import os
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json

# Add src directory to path for imports
import sys
import os
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import constants
from settings.constants import (
    LOG_LEVEL_MINIMAL,
    LOG_LEVEL_STANDARD,
    LOG_LEVEL_VERBOSE,
    DEFAULT_LOG_LEVEL
)

class ServiceMonitor:
    """Comprehensive monitoring and observability for all services"""
    
    def __init__(self, log_level: str = DEFAULT_LOG_LEVEL):
        self.log_level = log_level
        self.services = {}
        self.service_stats = defaultdict(lambda: {
            'start_time': None,
            'total_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'last_call_time': None,
            'last_success_time': None,
            'last_error_time': None,
            'avg_response_time': 0,
            'response_times': deque(maxlen=100),
            'error_history': deque(maxlen=50),
            'status': 'IDLE'
        })
        
        self.system_stats = {
            'start_time': datetime.now(),
            'cpu_usage': 0,
            'memory_usage': 0,
            'thread_count': 0,
            'database_size': 0
        }
        
        self.monitoring_active = False
        self.monitor_thread = None
        
    def register_service(self, service_name: str, service_instance):
        """Register a service for monitoring"""
        self.services[service_name] = service_instance
        self.service_stats[service_name]['start_time'] = datetime.now()
        self.service_stats[service_name]['status'] = 'REGISTERED'
        print(f"🔍 Monitoring service: {service_name}")
    
    def record_service_call(self, service_name: str, success: bool, response_time: float = 0, error: str = None):
        """Record a service call for statistics"""
        if service_name not in self.service_stats:
            return
            
        stats = self.service_stats[service_name]
        stats['total_calls'] += 1
        stats['last_call_time'] = datetime.now()
        
        if success:
            stats['successful_calls'] += 1
            stats['last_success_time'] = datetime.now()
            stats['status'] = 'ACTIVE'
        else:
            stats['failed_calls'] += 1
            stats['last_error_time'] = datetime.now()
            stats['status'] = 'ERROR'
            if error:
                stats['error_history'].append({
                    'time': datetime.now(),
                    'error': error
                })
        
        if response_time > 0:
            stats['response_times'].append(response_time)
            stats['avg_response_time'] = sum(stats['response_times']) / len(stats['response_times'])
    
    def start_monitoring(self):
        """Start the monitoring thread"""
        if self.monitoring_active:
            return
            
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        print("🔍 Service monitoring started")
    
    def stop_monitoring(self):
        """Stop the monitoring thread"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        print("🔍 Service monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                self._update_system_stats()
                self._update_database_stats()
                self._display_status()
                time.sleep(2)  # Update every 2 seconds
            except Exception as e:
                print(f"✗ Monitoring error: {e}")
                time.sleep(5)
    
    def _update_system_stats(self):
        """Update system-level statistics"""
        try:
            process = psutil.Process(os.getpid())
            self.system_stats['cpu_usage'] = process.cpu_percent()
            self.system_stats['memory_usage'] = process.memory_info().rss / 1024 / 1024  # MB
            self.system_stats['thread_count'] = threading.active_count()
        except Exception as e:
            print(f"✗ System stats update error: {e}")
    
    def _update_database_stats(self):
        """Update database statistics"""
        try:
            from settings.constants import DATABASE_PATH
            if os.path.exists(DATABASE_PATH):
                self.system_stats['database_size'] = os.path.getsize(DATABASE_PATH) / 1024 / 1024  # MB
        except Exception as e:
            print(f"✗ Database stats update error: {e}")
    
    def _display_status(self):
        """Display comprehensive status information"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print("🔍 QQQ Trading System - Service Monitor")
        print("=" * 80)
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Runtime: {self._get_runtime()}")
        print("=" * 80)
        
        # System Overview
        print("\n📊 SYSTEM OVERVIEW:")
        print(f"  CPU Usage: {self.system_stats['cpu_usage']:.1f}%")
        print(f"  Memory: {self.system_stats['memory_usage']:.1f} MB")
        print(f"  Active Threads: {self.system_stats['thread_count']}")
        print(f"  Database Size: {self.system_stats['database_size']:.2f} MB")
        
        # Service Status
        print("\n🔧 SERVICE STATUS:")
        for service_name, stats in self.service_stats.items():
            status_icon = self._get_status_icon(stats['status'])
            uptime = self._get_uptime(stats['start_time'])
            success_rate = self._calculate_success_rate(stats)
            
            print(f"  {status_icon} {service_name}")
            print(f"    Status: {stats['status']}")
            print(f"    Uptime: {uptime}")
            print(f"    Calls: {stats['total_calls']} | Success: {success_rate:.1f}%")
            print(f"    Avg Response: {stats['avg_response_time']:.3f}s")
            
            if stats['last_error_time']:
                last_error = self._get_time_ago(stats['last_error_time'])
                print(f"    Last Error: {last_error}")
            
            if stats['error_history']:
                recent_errors = len([e for e in stats['error_history'] 
                                   if e['time'] > datetime.now() - timedelta(minutes=5)])
                if recent_errors > 0:
                    print(f"    Recent Errors: {recent_errors} (last 5 min)")
            print()
        
        # Thread Information
        print("\n🧵 THREAD INFORMATION:")
        self._display_thread_info()
        
        # Recent Activity
        print("\n📈 RECENT ACTIVITY:")
        self._display_recent_activity()
        
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop monitoring")
    
    def _get_status_icon(self, status: str) -> str:
        """Get status icon for display"""
        icons = {
            'IDLE': '⏸️',
            'REGISTERED': '📝',
            'ACTIVE': '✅',
            'ERROR': '❌',
            'WARNING': '⚠️'
        }
        return icons.get(status, '❓')
    
    def _get_runtime(self) -> str:
        """Get formatted runtime"""
        runtime = datetime.now() - self.system_stats['start_time']
        hours = runtime.seconds // 3600
        minutes = (runtime.seconds % 3600) // 60
        seconds = runtime.seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def _get_uptime(self, start_time) -> str:
        """Get formatted uptime for a service"""
        if not start_time:
            return "N/A"
        uptime = datetime.now() - start_time
        minutes = uptime.seconds // 60
        seconds = uptime.seconds % 60
        return f"{minutes}m {seconds}s"
    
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
    
    def _calculate_success_rate(self, stats) -> float:
        """Calculate success rate percentage"""
        if stats['total_calls'] == 0:
            return 0.0
        return (stats['successful_calls'] / stats['total_calls']) * 100
    
    def _display_thread_info(self):
        """Display detailed thread information"""
        try:
            for thread in threading.enumerate():
                if thread.name.startswith('Thread-') or thread.name.startswith('MainThread'):
                    continue
                print(f"  🧵 {thread.name}: {thread.ident} | Alive: {thread.is_alive()}")
        except Exception as e:
            print(f"  ✗ Thread info error: {e}")
    
    def _display_recent_activity(self):
        """Display recent service activity"""
        recent_activity = []
        for service_name, stats in self.service_stats.items():
            if stats['last_call_time']:
                recent_activity.append({
                    'service': service_name,
                    'time': stats['last_call_time'],
                    'status': stats['status']
                })
        
        # Sort by time, most recent first
        recent_activity.sort(key=lambda x: x['time'], reverse=True)
        
        for activity in recent_activity[:5]:  # Show last 5 activities
            time_ago = self._get_time_ago(activity['time'])
            status_icon = self._get_status_icon(activity['status'])
            print(f"  {status_icon} {activity['service']}: {time_ago}")
    
    def get_service_health_report(self) -> dict:
        """Get comprehensive health report for all services"""
        health_report = {
            'timestamp': datetime.now().isoformat(),
            'system': self.system_stats.copy(),
            'services': {}
        }
        
        for service_name, stats in self.service_stats.items():
            health_report['services'][service_name] = {
                'status': stats['status'],
                'uptime': self._get_uptime(stats['start_time']),
                'total_calls': stats['total_calls'],
                'success_rate': self._calculate_success_rate(stats),
                'avg_response_time': stats['avg_response_time'],
                'recent_errors': len([e for e in stats['error_history'] 
                                   if e['time'] > datetime.now() - timedelta(minutes=15)])
            }
        
        return health_report
    
    def export_health_report(self, filename: str = None):
        """Export health report to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"health_report_{timestamp}.json"
        
        try:
            health_report = self.get_service_health_report()
            with open(filename, 'w') as f:
                json.dump(health_report, f, indent=2, default=str)
            print(f"✓ Health report exported to {filename}")
        except Exception as e:
            print(f"✗ Health report export error: {e}")
