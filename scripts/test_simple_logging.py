#!/usr/bin/env python3
"""
Simple test script to verify Grafana logging is working
"""
import sys
import os
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from utils.grafana_logger import get_logger

def main():
    print("🧪 Testing Grafana Logging Integration...")
    
    # Get logger
    logger = get_logger("TestSystem")
    
    # Send test logs
    logger.info("🚀 Test system starting up", extra_data={
        "test_type": "integration",
        "timestamp": time.time()
    })
    
    logger.info("📊 Sending test metrics", extra_data={
        "metric_name": "test_counter",
        "value": 42,
        "unit": "count"
    })
    
    logger.warning("⚠️ Test warning message", extra_data={
        "warning_code": "TEST_001",
        "message": "This is a test warning"
    })
    
    logger.error("❌ Test error message", extra_data={
        "error_code": "TEST_ERR_001",
        "severity": "low"
    })
    
    logger.api_call("GET", "/test/endpoint", 200, 0.15, extra_data={
        "test": True,
        "response_size": 1024
    })
    
    logger.performance("test_operation", 0.25, extra_data={
        "operation_type": "test",
        "iterations": 100
    })
    
    logger.trade_signal("BUY", "QQQ", 150.25, 0.85, extra_data={
        "strategy": "test_strategy"
    })
    
    print("✅ Test logs sent! Check Grafana to see if they appear.")
    print("🔍 Look for logs with service='TestSystem'")

if __name__ == "__main__":
    main()
