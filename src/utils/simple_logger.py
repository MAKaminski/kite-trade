#!/usr/bin/env python3
"""
Simple Logging System for Kite-Trade
Easy integration with Grafana Cloud and local monitoring
"""

import os
import sys
import time
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

class SimpleLogger:
    """Simple, reliable logging system"""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.start_time = time.time()
        
        # Setup local logging
        self._setup_logging()
        
        # Log startup
        self.info(f"🚀 {service_name} service started")
    
    def _setup_logging(self):
        """Setup local file and console logging"""
        # Create logs directory
        log_dir = Path.cwd() / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        # Create service-specific log file
        log_file = log_dir / f"{self.service_name.lower().replace(' ', '_')}.log"
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(self.service_name)
    
    def _log_with_metadata(self, level: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log message with metadata for easy parsing"""
        metadata = {
            'timestamp': datetime.utcnow().isoformat(),
            'service': self.service_name,
            'level': level.upper(),
            'uptime': time.time() - self.start_time,
            'host': os.getenv('HOSTNAME', 'unknown')
        }
        
        if extra_data:
            metadata.update(extra_data)
        
        # Log to file with metadata
        log_entry = f"{message} | {json.dumps(metadata)}"
        
        if level.upper() == 'INFO':
            self.logger.info(log_entry)
        elif level.upper() == 'WARNING':
            self.logger.warning(log_entry)
        elif level.upper() == 'ERROR':
            self.logger.error(log_entry)
        elif level.upper() == 'CRITICAL':
            self.logger.critical(log_entry)
    
    def info(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log info message"""
        self._log_with_metadata('INFO', message, extra_data)
    
    def warning(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log warning message"""
        self._log_with_metadata('WARNING', message, extra_data)
    
    def error(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log error message"""
        self._log_with_metadata('ERROR', message, extra_data)
    
    def critical(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log critical message"""
        self._log_with_metadata('CRITICAL', message, extra_data)
    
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
    
    def health_check(self, status: str, details: Optional[Dict[str, Any]] = None):
        """Log health check status"""
        message = f"Health Check: {status}"
        
        health_data = {
            'status': status,
            'log_type': 'health_check',
            'uptime': time.time() - self.start_time
        }
        
        if details:
            health_data.update(details)
        
        self.info(message, health_data)

# Convenience function
def get_logger(service_name: str) -> SimpleLogger:
    """Get a simple logger instance for a service"""
    return SimpleLogger(service_name)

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
    logger.health_check("healthy", {"cpu": "5%", "memory": "100MB"})
    
    print("✅ Logger test completed - check logs/ directory")
    print("📁 Logs are stored in: logs/ directory")
    print("📊 For Grafana integration, use log aggregation tools")
