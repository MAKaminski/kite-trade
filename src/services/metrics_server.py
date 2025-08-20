#!/usr/bin/env python3
"""
Metrics Server for Kite-Trade System
Exposes Prometheus metrics on HTTP endpoints for monitoring
"""

import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import json

# Import metrics
from utils.prometheus_metrics import get_metrics_collector

class MetricsHandler(BaseHTTPRequestHandler):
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

class MetricsServer:
    """HTTP server for exposing Prometheus metrics"""
    
    def __init__(self, service_name: str, port: int, host: str = '0.0.0.0'):
        self.service_name = service_name
        self.port = port
        self.host = host
        self.metrics_collector = get_metrics_collector(service_name)
        self.server = None
        self.is_running = False
        
        # Start background metrics collection
        self._start_background_collection()
    
    def _start_background_collection(self):
        """Start background collection of metrics"""
        def collect_metrics():
            while self.is_running:
                try:
                    # Update service health
                    self.metrics_collector.set_service_health(True)
                    
                    # Record service call
                    self.metrics_collector.record_service_call("metrics_collection", True, 0.001)
                    
                    # Sleep for collection interval
                    time.sleep(15)
                    
                except Exception as e:
                    print(f"Error in background metrics collection: {e}")
                    time.sleep(60)
        
        self._collection_thread = threading.Thread(target=collect_metrics, daemon=True)
        self._collection_thread.start()
    
    def start(self):
        """Start the metrics server"""
        try:
            # Create custom handler with metrics collector
            class CustomMetricsHandler(MetricsHandler):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, metrics_collector=self.metrics_collector, **kwargs)
            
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

def create_metrics_server(service_name: str, port: int) -> MetricsServer:
    """Create a metrics server for a specific service"""
    return MetricsServer(service_name, port)

if __name__ == "__main__":
    # Test the metrics server
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python metrics_server.py <service_name> <port>")
        print("Example: python metrics_server.py kite-trade-system 8000")
        sys.exit(1)
    
    service_name = sys.argv[1]
    port = int(sys.argv[2])
    
    # Create and start server
    server = create_metrics_server(service_name, port)
    
    try:
        server.start()
        
        # Keep running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        server.stop()
        print("✅ Shutdown complete")
