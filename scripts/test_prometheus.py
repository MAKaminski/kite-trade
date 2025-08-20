#!/usr/bin/env python3
"""
Test Script for Prometheus Setup
Verifies that all components are working correctly
"""

import time
import requests
import subprocess
from pathlib import Path

def test_metrics_collector():
    """Test the Prometheus metrics collector"""
    print("🧪 Testing Metrics Collector...")
    
    try:
        # Import and test metrics collector
        import sys
        src_path = Path(__file__).parent.parent / 'src'
        sys.path.insert(0, str(src_path))
        
        from utils.prometheus_metrics import get_metrics_collector
        
        # Create metrics collector
        metrics = get_metrics_collector("TestService")
        
        # Record some test metrics
        metrics.record_api_call("/api/test", "GET", 200, 0.125, 1024)
        metrics.record_service_call("data_processing", True, 0.045)
        metrics.record_trade_signal("BUY", "QQQ", 0.85)
        metrics.set_service_health(True)
        
        # Generate metrics
        metrics_data = metrics.generate_metrics()
        
        if "api_calls_total" in metrics_data and "trade_signals_total" in metrics_data:
            print("✅ Metrics collector working correctly")
            return True
        else:
            print("❌ Metrics collector not generating expected metrics")
            return False
            
    except Exception as e:
        print(f"❌ Metrics collector test failed: {e}")
        return False

def test_metrics_server():
    """Test the metrics HTTP server"""
    print("\n🧪 Testing Metrics Server...")
    
    try:
        import sys
        src_path = Path(__file__).parent.parent / 'src'
        sys.path.insert(0, str(src_path))
        
        from utils.metrics_server import start_metrics_server
        
        # Start metrics server
        server = start_metrics_server(service_name="TestService")
        
        # Wait for server to start
        time.sleep(3)
        
        # Test endpoints
        endpoints = [
            ("/", "HTML content"),
            ("/health", "health status"),
            ("/metrics", "Prometheus metrics")
        ]
        
        all_working = True
        for endpoint, expected in endpoints:
            try:
                response = requests.get(f"http://localhost:8000{endpoint}", timeout=5)
                if response.status_code == 200:
                    print(f"✅ {endpoint}: Working")
                else:
                    print(f"❌ {endpoint}: Status {response.status_code}")
                    all_working = False
            except Exception as e:
                print(f"❌ {endpoint}: Failed - {e}")
                all_working = False
        
        # Stop server
        server.stop()
        
        # Wait a moment for cleanup
        time.sleep(1)
        
        return all_working
        
    except Exception as e:
        print(f"❌ Metrics server test failed: {e}")
        return False

def test_prometheus_connection():
    """Test Prometheus connection"""
    print("\n🧪 Testing Prometheus Connection...")
    
    try:
        # Check if Prometheus is running
        response = requests.get("http://localhost:9090/-/healthy", timeout=10)
        if response.status_code == 200:
            print("✅ Prometheus is accessible")
            
            # Check targets
            targets_response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
            if targets_response.status_code == 200:
                print("✅ Prometheus targets endpoint working")
                return True
            else:
                print("❌ Prometheus targets endpoint not accessible")
                return False
        else:
            print(f"❌ Prometheus health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Prometheus not accessible (not running or wrong port)")
        return False
    except Exception as e:
        print(f"❌ Prometheus test failed: {e}")
        return False

def test_grafana_connection():
    """Test Grafana connection"""
    print("\n🧪 Testing Grafana Connection...")
    
    try:
        # Check if Grafana is running
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("✅ Grafana is accessible")
            
            # Check data sources with authentication
            datasources_response = requests.get(
                "http://localhost:3000/api/datasources", 
                auth=('admin', 'admin'),
                timeout=10
            )
            if datasources_response.status_code == 200:
                print("✅ Grafana data sources endpoint working")
                return True
            else:
                print(f"❌ Grafana data sources endpoint failed: {datasources_response.status_code}")
                return False
        else:
            print(f"❌ Grafana health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Grafana not accessible (not running or wrong port)")
        return False
    except Exception as e:
        print(f"❌ Grafana test failed: {e}")
        return False

def test_alertmanager_connection():
    """Test Alertmanager connection"""
    print("\n🧪 Testing Alertmanager Connection...")
    
    try:
        # Check if Alertmanager is running
        response = requests.get("http://localhost:9093/-/healthy", timeout=10)
        if response.status_code == 200:
            print("✅ Alertmanager is accessible")
            return True
        else:
            print(f"❌ Alertmanager health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Alertmanager not accessible (not running or wrong port)")
        return False
    except Exception as e:
        print(f"❌ Alertmanager test failed: {e}")
        return False

def check_docker_services():
    """Check Docker services status"""
    print("\n🧪 Checking Docker Services...")
    
    try:
        # Check if docker-compose is available
        result = subprocess.run(['docker-compose', 'ps'], 
                              capture_output=True, text=True, check=True)
        
        if result.returncode == 0:
            print("✅ Docker Compose services:")
            print(result.stdout)
            return True
        else:
            print("❌ Docker Compose command failed")
            return False
            
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker Compose not available")
        return False

def main():
    """Run all tests"""
    print("🚀 Kite-Trade Prometheus Setup Test")
    print("=" * 50)
    
    tests = [
        ("Metrics Collector", test_metrics_collector),
        ("Metrics Server", test_metrics_server),
        ("Docker Services", check_docker_services),
        ("Prometheus", test_prometheus_connection),
        ("Alertmanager", test_alertmanager_connection),
        ("Grafana", test_grafana_connection),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your Prometheus setup is working correctly.")
        print("\n📚 Next steps:")
        print("1. Access Grafana at http://localhost:3000 (admin/admin)")
        print("2. Import your Kite-Trade dashboards")
        print("3. Start your services with metrics endpoints")
        print("4. Configure alerts in Alertmanager")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("1. Run: python3 scripts/setup_prometheus.py")
        print("2. Check Docker containers: docker-compose ps")
        print("3. View logs: docker-compose logs")
        print("4. Refer to docs/PROMETHEUS_SETUP.md")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        exit(1)
