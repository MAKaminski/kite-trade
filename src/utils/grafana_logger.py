#!/usr/bin/env python3
"""
Grafana Cloud Logging Utility for Kite-Trade System
Provides centralized logging with real-time monitoring capabilities
"""

import os
import sys
import time
import json
import logging
import requests
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Add src to path for imports
try:
    src_path = Path(__file__).parent.parent
    sys.path.insert(0, str(src_path))
except NameError:
    src_path = Path.cwd() / 'src'
    sys.path.insert(0, str(src_path))

class GrafanaLogger:
    """Centralized logging with Grafana Cloud integration"""
    
    def __init__(self, service_name: str, grafana_url: Optional[str] = None, grafana_key: Optional[str] = None):
        self.service_name = service_name
        self.grafana_url = grafana_url or os.getenv('GRAFANA_URL')
        self.grafana_key = grafana_key or os.getenv('GRAFANA_API_KEY')
        
        # Initialize local logging
        self._setup_local_logging()
        
        # Initialize Grafana if credentials provided
        self.grafana_enabled = bool(self.grafana_url and self.grafana_key)
        if self.grafana_enabled:
            self._setup_grafana_logging()
    
    def _setup_local_logging(self):
        """Setup local file logging"""
        log_dir = Path.cwd() / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        # Create service-specific log file
        log_file = log_dir / f"{self.service_name.lower().replace(' ', '_')}.log"
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),  # Simple file handler
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(self.service_name)
    
    def _setup_grafana_logging(self):
        """Setup Grafana Cloud logging"""
        if not self.grafana_enabled:
            return
        
        # Test Grafana connection
        try:
            headers = {
                'Authorization': f'Bearer {self.grafana_key}',
                'Content-Type': 'application/json'
            }
            
            # Test endpoint
            test_response = requests.get(f"{self.grafana_url}/api/health", headers=headers, timeout=30)
            if test_response.status_code == 200:
                self.logger.info("✅ Grafana Cloud connection established")
            else:
                self.logger.warning(f"⚠️  Grafana connection test failed: {test_response.status_code}")
                self.grafana_enabled = False
                
        except Exception as e:
            self.logger.warning(f"⚠️  Grafana connection failed: {e}")
            self.grafana_enabled = False
    
    def _send_to_grafana(self, level: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Send log entry to Grafana Cloud"""
        if not self.grafana_enabled:
            return
        
        try:
            log_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'service': self.service_name,
                'level': level.upper(),
                'message': message,
                'host': os.getenv('HOSTNAME', 'unknown'),
                'environment': os.getenv('ENVIRONMENT', 'development')
            }
            
            if extra_data:
                log_entry.update(extra_data)
            
            headers = {
                'Authorization': f'Bearer {self.grafana_key}',
                'Content-Type': 'application/json'
            }
            
            # Send to Grafana Loki (log aggregation)
            loki_url = f"{self.grafana_url}/loki/api/v1/push"
            response = requests.post(
                loki_url,
                json={'streams': [{'stream': {'service': self.service_name}, 'values': [[str(int(time.time() * 1e9)), json.dumps(log_entry)]]}]},
                headers=headers,
                timeout=30
            )
            
            if response.status_code not in [200, 204]:
                self.logger.warning(f"⚠️  Grafana log send failed: {response.status_code}")
                
        except Exception as e:
            self.logger.warning(f"⚠️  Grafana log send error: {e}")
    
    def info(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log info message"""
        self.logger.info(message)
        self._send_to_grafana('info', message, extra_data)
    
    def warning(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log warning message"""
        self.logger.warning(message)
        self._send_to_grafana('warning', message, extra_data)
    
    def error(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log error message"""
        self.logger.error(message)
        self._send_to_grafana('error', message, extra_data)
    
    def critical(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log critical message"""
        self.logger.critical(message)
        self._send_to_grafana('critical', message, extra_data)
    
    def api_call(self, endpoint: str, method: str, status_code: int, response_time: float, extra_data: Optional[Dict[str, Any]] = None):
        """Log API call details"""
        message = f"API {method} {endpoint} - {status_code} ({response_time:.3f}s)"
        
        api_data = {
            'endpoint': endpoint,
            'method': method,
            'status_code': status_code,
            'response_time': response_time,
            'log_type': 'api_call'
        }
        
        if extra_data:
            api_data.update(extra_data)
        
        if status_code >= 400:
            self.error(message, api_data)
        elif status_code >= 300:
            self.warning(message, api_data)
        else:
            self.info(message, api_data)
    
    def performance(self, operation: str, duration: float, extra_data: Optional[Dict[str, Any]] = None):
        """Log performance metrics"""
        message = f"Performance: {operation} took {duration:.3f}s"
        
        perf_data = {
            'operation': operation,
            'duration': duration,
            'log_type': 'performance'
        }
        
        if extra_data:
            perf_data.update(extra_data)
        
        self.info(message, perf_data)
    
    def trade_signal(self, signal_type: str, ticker: str, price: float, confidence: float, extra_data: Optional[Dict[str, Any]] = None):
        """Log trade signals"""
        message = f"Trade Signal: {signal_type} {ticker} @ ${price:.2f} (confidence: {confidence:.2%})"
        
        signal_data = {
            'signal_type': signal_type,
            'ticker': ticker,
            'price': price,
            'confidence': confidence,
            'log_type': 'trade_signal'
        }
        
        if extra_data:
            signal_data.update(extra_data)
        
        self.info(message, signal_data)

# Convenience function to create logger
def get_logger(service_name: str) -> GrafanaLogger:
    """Get a Grafana logger instance for a service"""
    return GrafanaLogger(service_name)

# Example usage
if __name__ == "__main__":
    # Test the logger
    logger = get_logger("TestService")
    
    logger.info("🚀 Test service started")
    logger.api_call("/api/test", "GET", 200, 0.125)
    logger.performance("data_processing", 0.045)
    logger.trade_signal("BUY", "QQQ", 150.25, 0.85)
    logger.warning("⚠️  Test warning message")
    logger.error("❌ Test error message")
    
    print("✅ Logger test completed - check logs/ directory and Grafana Cloud")
