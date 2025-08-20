#!/usr/bin/env python3
"""
Simple Test Metrics Service
Demonstrates the complete Prometheus metrics flow
"""

import time
import requests
from src.utils.prometheus_metrics import get_metrics_collector
from src.utils.metrics_server import start_metrics_server

def main():
    print("🚀 Starting Kite-Trade Test Metrics Service")
    print("=" * 50)
    
    # Create metrics collector
    print("📊 Creating metrics collector...")
    metrics = get_metrics_collector("TestTradingService")
    
    # Start metrics server
    print("🌐 Starting metrics server on port 8000...")
    server = start_metrics_server(port=8000, service_name="TestTradingService")
    
    # Wait for server to start
    time.sleep(3)
    
    print("\n✅ Service is running!")
    print("📊 Metrics endpoint: http://localhost:8000/metrics")
    print("❤️  Health endpoint: http://localhost:8000/health")
    
    # Record some test metrics
    print("\n📈 Recording test metrics...")
    
    # Record trade signals
    metrics.record_trade_signal("BUY", "QQQ", 0.85)
    metrics.record_trade_signal("SELL", "SPY", 0.72)
    metrics.record_trade_signal("BUY", "AAPL", 0.91)
    
    # Record API calls
    metrics.record_api_call("/api/market-data", "GET", 200, 0.125, 2048)
    metrics.record_api_call("/api/signals", "POST", 201, 0.089, 512)
    metrics.record_api_call("/api/portfolio", "GET", 200, 0.067, 1024)
    
    # Record service operations
    metrics.record_service_call("signal_generation", True, 0.045)
    metrics.record_service_call("data_processing", True, 0.123)
    metrics.record_service_call("risk_calculation", True, 0.078)
    
    # Set some business metrics
    metrics.set_strategy_performance("crossover", "win_rate", "1h", 0.68)
    metrics.set_market_volatility("QQQ", "1h", "realized", 0.24)
    metrics.set_trend_strength("SMA", "QQQ", "1h", 0.82)
    
    print("✅ Test metrics recorded!")
    
    # Test the endpoints
    print("\n🧪 Testing endpoints...")
    try:
        # Test root endpoint
        response = requests.get("http://localhost:8000/", timeout=5)
        print(f"✅ Root endpoint: {response.status_code}")
        
        # Test health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"✅ Health endpoint: {response.status_code}")
        
        # Test metrics endpoint
        response = requests.get("http://localhost:8000/metrics", timeout=5)
        print(f"✅ Metrics endpoint: {response.status_code}")
        
        # Show some metrics
        metrics_text = response.text
        trade_signals = metrics_text.count("trade_signals_total")
        api_calls = metrics_text.count("api_calls_total")
        service_calls = metrics_text.count("service_calls_total")
        
        print(f"📊 Metrics found: {trade_signals} trade signals, {api_calls} API calls, {service_calls} service calls")
        
    except Exception as e:
        print(f"❌ Endpoint test failed: {e}")
    
    print("\n🎯 Service is ready for Prometheus scraping!")
    print("📊 Prometheus will collect metrics every 10 seconds")
    print("📈 Grafana will display the data in real-time")
    
    print("\n⏳ Keeping service running for 2 minutes...")
    print("   Press Ctrl+C to stop early")
    
    try:
        # Keep the service running
        start_time = time.time()
        while time.time() - start_time < 120:  # Run for 2 minutes
            time.sleep(10)
            # Record some ongoing metrics
            metrics.record_api_call("/api/heartbeat", "GET", 200, 0.001, 64)
            print(f"⏱️  Service running... ({int(time.time() - start_time)}s)")
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping service...")
    
    # Stop the server
    server.stop()
    print("✅ Service stopped!")

if __name__ == "__main__":
    main()
