#!/usr/bin/env python3
"""
Test Grafana Integration
Verify that your system can send data to Grafana
"""

import os
import time
import sys
from pathlib import Path
sys.path.append('src')
from utils.grafana_logger import get_logger

def test_grafana_integration():
    """Test sending various types of data to Grafana"""
    
    print("🧪 Testing Grafana Integration")
    print("=" * 50)
    
    # Check environment variables
    grafana_url = os.getenv('GRAFANA_URL')
    grafana_key = os.getenv('GRAFANA_API_KEY')
    
    if not grafana_url or not grafana_key:
        print("❌ Grafana credentials not found")
        print("   Set GRAFANA_URL and GRAFANA_API_KEY environment variables")
        return False
    
    print(f"✅ Grafana URL: {grafana_url}")
    print(f"✅ API Key: {grafana_key[:20]}...{grafana_key[-10:]}")
    print()
    
    try:
        # Create logger
        logger = get_logger("GrafanaTest")
        print("✅ Logger created successfully")
        
        # Test different log types
        print("\n📝 Testing log types...")
        
        logger.info("🚀 Test service started", extra_data={
            "service": "GrafanaTest",
            "version": "1.0.0",
            "environment": "testing"
        })
        print("✅ Info log sent")
        
        logger.api_call("/test/endpoint", "GET", 200, 0.125, extra_data={
            "test": True,
            "endpoint": "/test/endpoint"
        })
        print("✅ API call log sent")
        
        logger.performance("test_operation", 0.045, extra_data={
            "operation": "test_operation",
            "test": True
        })
        print("✅ Performance log sent")
        
        logger.trade_signal("BUY", "QQQ", 150.25, 0.85, extra_data={
            "test": True,
            "signal_type": "BUY"
        })
        print("✅ Trade signal log sent")
        
        logger.warning("⚠️ Test warning message", extra_data={
            "test": True,
            "warning_type": "test"
        })
        print("✅ Warning log sent")
        
        print("\n🎉 All test logs sent successfully!")
        print("📊 Check your Grafana dashboards for the test data")
        print(f"🌐 View at: {grafana_url}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Grafana integration: {e}")
        return False

if __name__ == "__main__":
    success = test_grafana_integration()
    if success:
        print("\n✅ Grafana integration test completed successfully!")
    else:
        print("\n❌ Grafana integration test failed!")
