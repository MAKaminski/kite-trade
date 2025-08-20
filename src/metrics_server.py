#!/usr/bin/env python3
"""
Standalone Metrics Server for Kite-Trade System
Exposes Prometheus metrics without full service dependencies
"""

import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import json
import psutil

# Import prometheus_client directly
from prometheus_client import (
    Counter, Histogram, Gauge, Summary, 
    generate_latest, CONTENT_TYPE_LATEST,
    CollectorRegistry
)

class StandaloneMetricsHandler(BaseHTTPRequestHandler):
    """HTTP handler for metrics endpoints"""
    
    def __init__(self, *args, metrics_collector=None, **kwargs):
        self.metrics_collector = metrics_collector
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        if path == '/metrics':
            self._handle_metrics()
        elif path == '/health':
            self._handle_health()
        elif path == '/':
            self._handle_root()
        else:
            self._handle_not_found()
    
    def _handle_metrics(self):
        """Handle /metrics endpoint"""
        try:
            metrics_data = self.metrics_collector.generate_metrics()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; version=0.0.4; charset=utf-8')
            self.end_headers()
            self.wfile.write(metrics_data.encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(f"Error generating metrics: {str(e)}".encode('utf-8'))
    
    def _handle_health(self):
        """Handle /health endpoint"""
        health_data = {
            "status": "healthy",
            "timestamp": time.time(),
            "service": self.metrics_collector.service_name
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(health_data).encode('utf-8'))
    
    def _handle_root(self):
        """Handle root endpoint"""
        root_data = {
            "service": "Kite-Trade Metrics Server",
            "version": "1.0.0",
            "endpoints": {
                "/metrics": "Prometheus metrics",
                "/health": "Health check",
                "/": "This information"
            }
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(root_data, indent=2).encode('utf-8'))
    
    def _handle_not_found(self):
        """Handle 404 errors"""
        self.send_response(404)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write("Not Found".encode('utf-8'))
    
    def log_message(self, format, *args):
        """Override logging to use our logger"""
        # Suppress default HTTP server logging
        pass

class StandaloneMetricsCollector:
    """Standalone Prometheus metrics collector"""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.registry = CollectorRegistry()
        self._start_time = time.time()
        
        # Initialize metrics
        self._init_metrics()
        
        # Start background collection
        self._start_background_collection()
    
    def _init_metrics(self):
        """Initialize all metrics"""
        # Service metrics
        self.service_health_status = Gauge(
            'service_health_status',
            'Service health status (1=healthy, 0=unhealthy)',
            ['service'],
            registry=self.registry
        )
        
        self.service_uptime_seconds = Gauge(
            'service_uptime_seconds',
            'Service uptime in seconds',
            ['service'],
            registry=self.registry
        )
        
        # System metrics
        self.memory_usage_bytes = Gauge(
            'memory_usage_bytes',
            'Current memory consumption in bytes',
            ['service', 'type'],
            registry=self.registry
        )
        
        self.cpu_usage_percent = Gauge(
            'cpu_usage_percent',
            'CPU utilization percentage',
            ['service'],
            registry=self.registry
        )
        
        self.disk_usage_bytes = Gauge(
            'disk_usage_bytes',
            'Disk usage in bytes',
            ['path', 'type'],
            registry=self.registry
        )
        
        # Custom metrics for this service
        self.metrics_requests_total = Counter(
            'metrics_requests_total',
            'Total number of metrics requests',
            ['service', 'endpoint'],
            registry=self.registry
        )
        
        self.metrics_generation_duration_seconds = Histogram(
            'metrics_generation_duration_seconds',
            'Time to generate metrics in seconds',
            ['service'],
            buckets=[0.001, 0.01, 0.1, 0.5, 1.0],
            registry=self.registry
        )
        
        # Set initial values
        self.service_health_status.labels(service=self.service_name).set(1)
    
    def _start_background_collection(self):
        """Start background collection of system metrics"""
        def collect_system_metrics():
            while True:
                try:
                    # Update service uptime
                    uptime = time.time() - self._start_time
                    self.service_uptime_seconds.labels(service=self.service_name).set(uptime)
                    
                    # Collect system metrics
                    self._collect_memory_metrics()
                    self._collect_cpu_metrics()
                    self._collect_disk_metrics()
                    
                    # Sleep for collection interval
                    time.sleep(15)
                    
                except Exception as e:
                    print(f"Error collecting system metrics: {e}")
                    time.sleep(60)
        
        self._collector_thread = threading.Thread(
            target=collect_system_metrics, 
            daemon=True
        )
        self._collector_thread.start()
    
    def _collect_memory_metrics(self):
        """Collect memory usage metrics"""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            
            self.memory_usage_bytes.labels(
                service=self.service_name, 
                type='rss'
            ).set(memory_info.rss)
            
            self.memory_usage_bytes.labels(
                service=self.service_name, 
                type='vms'
            ).set(memory_info.vms)
            
        except Exception as e:
            print(f"Error collecting memory metrics: {e}")
    
    def _collect_cpu_metrics(self):
        """Collect CPU usage metrics"""
        try:
            process = psutil.Process()
            cpu_percent = process.cpu_percent()
            
            self.cpu_usage_percent.labels(
                service=self.service_name
            ).set(cpu_percent)
            
        except Exception as e:
            print(f"Error collecting CPU metrics: {e}")
    
    def _collect_disk_metrics(self):
        """Collect disk usage metrics"""
        try:
            # Check current working directory
            cwd = psutil.disk_usage('.')
            self.disk_usage_bytes.labels(
                path='.', 
                type='total'
            ).set(cwd.total)
            
            self.disk_usage_bytes.labels(
                path='.', 
                type='used'
            ).set(cwd.used)
            
            self.disk_usage_bytes.labels(
                path='.', 
                type='free'
            ).set(cwd.free)
            
        except Exception as e:
            print(f"Error collecting disk metrics: {e}")
    
    def record_metrics_request(self, endpoint: str):
        """Record a metrics request"""
        self.metrics_requests_total.labels(
            service=self.service_name,
            endpoint=endpoint
        ).inc()
    
    def generate_metrics(self) -> str:
        """Generate metrics in Prometheus format"""
        start_time = time.time()
        
        try:
            # Record the request
            self.record_metrics_request('/metrics')
            
            # Generate metrics
            metrics = generate_latest(self.registry).decode('utf-8')
            
            # Record generation time
            duration = time.time() - start_time
            self.metrics_generation_duration_seconds.labels(
                service=self.service_name
            ).observe(duration)
            
            return metrics
            
        except Exception as e:
            print(f"Error generating metrics: {e}")
            return f"# Error generating metrics: {e}"

class StandaloneMetricsServer:
    """HTTP server for exposing Prometheus metrics"""
    
    def __init__(self, service_name: str, port: int, host: str = '0.0.0.0'):
        self.service_name = service_name
        self.port = port
        self.host = host
        self.metrics_collector = StandaloneMetricsCollector(service_name)
        self.server = None
        self.is_running = False
    
    def start(self):
        """Start the metrics server"""
        try:
            # Create custom handler with metrics collector
            metrics_collector = self.metrics_collector  # Capture reference
            
            class CustomMetricsHandler(StandaloneMetricsHandler):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, metrics_collector=metrics_collector, **kwargs)
            
            # Create and start server
            self.server = HTTPServer((self.host, self.port), CustomMetricsHandler)
            self.is_running = True
            
            print(f"🚀 {self.service_name} metrics server starting on {self.host}:{self.port}")
            print(f"📊 Metrics available at: http://{self.host}:{self.port}/metrics")
            print(f"❤️  Health check at: http://{self.host}:{self.port}/health")
            
            # Start server in a separate thread
            self._server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self._server_thread.start()
            
            print(f"✅ {self.service_name} metrics server started successfully")
            
        except Exception as e:
            print(f"❌ Failed to start {self.service_name} metrics server: {e}")
            self.is_running = False
    
    def stop(self):
        """Stop the metrics server"""
        if self.server:
            self.is_running = False
            self.server.shutdown()
            self.server.server_close()
            print(f"🛑 {self.service_name} metrics server stopped")
    
    def get_metrics_collector(self):
        """Get the metrics collector instance"""
        return self.metrics_collector

def create_standalone_metrics_server(service_name: str, port: int) -> StandaloneMetricsServer:
    """Create a standalone metrics server for a service"""
    return StandaloneMetricsServer(service_name, port)

if __name__ == "__main__":
    # Test the standalone metrics server
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python standalone_metrics_server.py <service_name> <port>")
        print("Example: python standalone_metrics_server.py kite-trade-system 8000")
        sys.exit(1)
    
    service_name = sys.argv[1]
    port = int(sys.argv[2])
    
    # Create and start server
    server = create_standalone_metrics_server(service_name, port)
    
    try:
        server.start()
        
        # Keep running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        server.stop()
        print("✅ Shutdown complete")
