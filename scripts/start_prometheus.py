#!/usr/bin/env python3
"""
Start Prometheus Services Script
Starts the Prometheus monitoring stack when Docker is ready
"""

import subprocess
import time
import requests
from pathlib import Path

def check_docker_running():
    """Check if Docker daemon is running"""
    try:
        result = subprocess.run(['docker', 'ps'], 
                              capture_output=True, text=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def start_services():
    """Start Prometheus services using Docker Compose"""
    print("🚀 Starting Prometheus services...")
    
    try:
        # Check if docker-compose.yml exists
        if not Path('docker-compose.yml').exists():
            print("❌ docker-compose.yml not found. Run setup first:")
            print("   python3 scripts/setup_prometheus_simple.py")
            return False
        
        # Start services
        subprocess.run(['docker-compose', 'up', '-d'], check=True)
        print("✅ Services started successfully")
        
        # Wait for services to be ready
        print("⏳ Waiting for services to be ready...")
        time.sleep(15)
        
        # Check service status
        check_service_status()
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start services: {e}")
        return False

def check_service_status():
    """Check if all services are running"""
    services = {
        'Prometheus': 'http://localhost:9090/-/healthy',
        'Alertmanager': 'http://localhost:9093/-/healthy',
        'Grafana': 'http://localhost:3000/api/health'
    }
    
    print("\n🔍 Checking service status...")
    
    for service_name, url in services.items():
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print(f"✅ {service_name}: Running")
            else:
                print(f"⚠️  {service_name}: Unexpected status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {service_name}: Not accessible - {e}")

def print_access_info():
    """Print access information for the services"""
    print("\n🌐 Access Information:")
    print("=" * 50)
    print("📊 Prometheus: http://localhost:9090")
    print("   - Metrics: http://localhost:9090/metrics")
    print("   - Targets: http://localhost:9090/targets")
    print("   - Rules: http://localhost:9090/rules")
    print("   - Alerts: http://localhost:9090/alerts")
    
    print("\n🚨 Alertmanager: http://localhost:9093")
    print("   - Alerts: http://localhost:9093/#/alerts")
    print("   - Silences: http://localhost:9093/#/silences")
    
    print("\n📈 Grafana: http://localhost:3000")
    print("   - Username: admin")
    print("   - Password: admin")
    print("   - Data Source: Prometheus (auto-configured)")
    
    print("\n🔧 Kite-Trade Metrics:")
    print("   - Main System: http://localhost:8000/metrics")
    print("   - API Service: http://localhost:8001/metrics")
    print("   - Trading Service: http://localhost:8002/metrics")
    print("   - Data Service: http://localhost:8003/metrics")

def main():
    """Main function"""
    print("🚀 Kite-Trade Prometheus Service Starter")
    print("=" * 50)
    
    # Check if Docker is running
    if not check_docker_running():
        print("❌ Docker is not running. Please start Docker Desktop first.")
        print("\n📚 To start Docker:")
        print("   • macOS: Open Docker Desktop application")
        print("   • Wait for Docker to fully start")
        print("   • Run this script again")
        return False
    
    print("✅ Docker is running")
    
    # Start services
    if start_services():
        print_access_info()
        
        print("\n✅ Services started successfully!")
        print("\n🧪 Test your setup:")
        print("   python3 scripts/test_prometheus.py")
        
    else:
        print("\n❌ Failed to start services. Please check the errors above.")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Startup interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        exit(1)
