#!/usr/bin/env python3
"""
Prometheus Metrics Server for Kite-Trade System
Exposes metrics via HTTP endpoint for Prometheus scraping
"""

import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from typing import Optional, Dict, Any

# Add src to path for imports
import sys
from pathlib import Path
try:
    src_path = Path(__file__).parent.parent
    sys.path.insert(0, str(src_path))
except NameError:
    src_path = Path.cwd() / 'src'
    sys.path.insert(0, str(src_path))

from utils.prometheus_metrics import KiteTradeMetrics

class MetricsHTTPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for metrics endpoint"""
    
    def __init__(self, *args, metrics_collector: Optional[KiteTradeMetrics] = None, **kwargs):
        self.metrics_collector = metrics_collector
        super().__init__(*args, **kwargs)
    
    @classmethod
    def create_with_collector(cls, metrics_collector: KiteTradeMetrics):
        """Class method to create handler with metrics collector"""
        def factory(*args, **kwargs):
            return cls(*args, metrics_collector=metrics_collector, **kwargs)
        return factory
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/metrics':
            self._handle_metrics()
        elif parsed_path.path == '/health':
            self._handle_health()
        elif parsed_path.path == '/':
            self._handle_root()
        else:
            self._handle_not_found()
    
    def _handle_metrics(self):
        """Handle /metrics endpoint"""
        try:
            if self.metrics_collector:
                metrics_data = self.metrics_collector.generate_metrics()
                self.send_response(200)
                self.send_header('Content-Type', 'text/plain; version=0.0.4; charset=utf-8')
                self.end_headers()
                # metrics_data is already a string, so we can encode it directly
                self.wfile.write(metrics_data.encode('utf-8'))
            else:
                self.send_response(503)
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(b'Metrics collector not available')
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(f'Error generating metrics: {str(e)}'.encode('utf-8'))
    
    def _handle_health(self):
        """Handle /health endpoint"""
        try:
            if self.metrics_collector:
                # Check if metrics collector is healthy
                health_status = {
                    'status': 'healthy',
                    'timestamp': time.time(),
                    'service': self.metrics_collector.service_name,
                    'uptime_seconds': time.time() - getattr(self.metrics_collector, '_start_time', 0)
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(str(health_status).encode('utf-8'))
            else:
                self.send_response(503)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"status": "unhealthy", "reason": "metrics_collector_not_available"}')
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(f'{{"status": "unhealthy", "reason": "{str(e)}"}}'.encode('utf-8'))
    
    def _handle_root(self):
        """Handle root endpoint"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Kite-Trade Metrics Server</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .endpoint {{ margin: 20px 0; padding: 15px; border-left: 4px solid #007cba; background: #f8f9fa; }}
                .endpoint h3 {{ margin-top: 0; color: #007cba; }}
                .endpoint code {{ background: #e9ecef; padding: 2px 6px; border-radius: 3px; }}
            </style>
        </head>
        <body>
            <h1>🚀 Kite-Trade Metrics Server</h1>
            <p>This server exposes Prometheus metrics for the Kite-Trade system.</p>
            
            <div class="endpoint">
                <h3>📊 Metrics Endpoint</h3>
                <p><code>/metrics</code> - Exposes all Prometheus metrics</p>
                <p>Use this endpoint to configure Prometheus scraping.</p>
            </div>
            
            <div class="endpoint">
                <h3>❤️ Health Check</h3>
                <p><code>/health</code> - Service health status</p>
                <p>Returns JSON with service health information.</p>
            </div>
            
            <div class="endpoint">
                <h3>🔧 Configuration</h3>
                <p>Add this server to your Prometheus configuration:</p>
                <pre><code>scrape_configs:
  - job_name: 'kite-trade-system'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s</code></pre>
            </div>
        </body>
        </html>
        """
        
        self.wfile.write(html_content.encode('utf-8'))
    
    def _handle_not_found(self):
        """Handle 404 errors"""
        self.send_response(404)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'Not Found')
    
    def log_message(self, format, *args):
        """Override to reduce logging noise"""
        # Only log errors and warnings
        if 'error' in format.lower() or 'warning' in format.lower():
            super().log_message(format, *args)

class MetricsServer:
    """Prometheus metrics server"""
    
    def __init__(self, host: str = 'localhost', port: int = 8000, 
                 service_name: str = 'kite-trade-system'):
        self.host = host
        self.port = port
        self.service_name = service_name
        self.server: Optional[HTTPServer] = None
        self.server_thread: Optional[threading.Thread] = None
        self.metrics_collector: Optional[KiteTradeMetrics] = None
        self.running = False
    
    def start(self, metrics_collector: Optional[KiteTradeMetrics] = None):
        """Start the metrics server"""
        if self.running:
            print(f"⚠️  Metrics server already running on {self.host}:{self.port}")
            return
        
        # Create metrics collector if not provided
        if not metrics_collector:
            self.metrics_collector = KiteTradeMetrics(self.service_name)
        else:
            self.metrics_collector = metrics_collector
        
        # Create server with handler factory
        handler_class = MetricsHTTPRequestHandler.create_with_collector(self.metrics_collector)
        self.server = HTTPServer((self.host, self.port), handler_class)
        
        # Start server in background thread
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        
        self.running = True
        print(f"🚀 Metrics server started on http://{self.host}:{self.port}")
        print(f"   📊 Metrics: http://{self.host}:{self.port}/metrics")
        print(f"   ❤️  Health: http://{self.host}:{self.port}/health")
    
    def _run_server(self):
        """Run the HTTP server"""
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Metrics server stopped by user")
        except Exception as e:
            print(f"❌ Metrics server error: {e}")
        finally:
            self.running = False
    
    def stop(self):
        """Stop the metrics server"""
        if not self.running:
            return
        
        if self.server:
            self.server.shutdown()
            self.server.server_close()
        
        self.running = False
        print("🛑 Metrics server stopped")
    
    def is_running(self) -> bool:
        """Check if server is running"""
        return self.running
    
    def get_metrics_collector(self) -> Optional[KiteTradeMetrics]:
        """Get the metrics collector instance"""
        return self.metrics_collector

# Convenience function to create and start metrics server
def start_metrics_server(host: str = 'localhost', port: int = 8000, 
                        service_name: str = 'kite-trade-system') -> MetricsServer:
    """Start a metrics server for the specified service"""
    server = MetricsServer(host, port, service_name)
    server.start()
    return server

# Example usage
if __name__ == "__main__":
    # Start metrics server
    server = start_metrics_server(service_name="TestService")
    
    try:
        # Keep the main thread alive
        while server.is_running():
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        server.stop()
    
    print("✅ Metrics server test completed!")
