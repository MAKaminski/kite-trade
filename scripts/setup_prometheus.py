#!/usr/bin/env python3
"""
Prometheus Setup Script for Kite-Trade System
Sets up Prometheus monitoring infrastructure
"""

import os
import sys
import subprocess
import requests
import time
from pathlib import Path

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker found: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker not found. Please install Docker first.")
        return False

def check_docker_compose():
    """Check if Docker Compose is available"""
    try:
        result = subprocess.run(['docker-compose', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker Compose found: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker Compose not found. Please install Docker Compose first.")
        return False

def create_docker_compose_file():
    """Create Docker Compose file for Prometheus stack"""
    compose_content = """version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: kite-trade-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./config/prometheus.yml:/etc/prometheus/prometheus.yml
      - ./config/rules:/etc/prometheus/rules
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=15d'
      - '--web.enable-lifecycle'
    restart: unless-stopped
    networks:
      - kite-trade-network

  alertmanager:
    image: prom/alertmanager:latest
    container_name: kite-trade-alertmanager
    ports:
      - "9093:9093"
    volumes:
      - ./config/alertmanager.yml:/etc/alertmanager/alertmanager.yml
      - alertmanager_data:/alertmanager
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
      - '--web.enable-lifecycle'
    restart: unless-stopped
    networks:
      - kite-trade-network

  grafana:
    image: grafana/grafana:latest
    container_name: kite-trade-grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana_data:/var/lib/grafana
      - ./config/grafana/provisioning:/etc/grafana/provisioning
    restart: unless-stopped
    networks:
      - kite-trade-network

volumes:
  prometheus_data:
  alertmanager_data:
  grafana_data:

networks:
  kite-trade-network:
    driver: bridge
"""
    
    compose_file = Path('docker-compose.yml')
    with open(compose_file, 'w') as f:
        f.write(compose_content)
    
    print(f"✅ Created {compose_file}")

def create_alertmanager_config():
    """Create Alertmanager configuration"""
    alertmanager_content = """global:
  resolve_timeout: 5m

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'web.hook'

receivers:
  - name: 'web.hook'
    webhook_configs:
      - url: 'http://127.0.0.1:5001/'

inhibit_rules:
  - source_match:
      severity: 'critical'
    target_match:
      severity: 'warning'
    equal: ['alertname', 'dev', 'instance']
"""
    
    config_dir = Path('config')
    config_dir.mkdir(exist_ok=True)
    
    alertmanager_file = config_dir / 'alertmanager.yml'
    with open(alertmanager_file, 'w') as f:
        f.write(alertmanager_content)
    
    print(f"✅ Created {alertmanager_file}")

def create_grafana_provisioning():
    """Create Grafana provisioning configuration"""
    # Create directories
    grafana_dir = Path('config/grafana/provisioning')
    grafana_dir.mkdir(parents=True, exist_ok=True)
    
    # Data sources
    datasources_dir = grafana_dir / 'datasources'
    datasources_dir.mkdir(exist_ok=True)
    
    datasource_content = """apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
"""
    
    datasource_file = datasources_dir / 'prometheus.yml'
    with open(datasource_file, 'w') as f:
        f.write(datasource_content)
    
    print(f"✅ Created {datasource_file}")
    
    # Dashboards
    dashboards_dir = grafana_dir / 'dashboards'
    dashboards_dir.mkdir(exist_ok=True)
    
    dashboard_provider_content = """apiVersion: 1

providers:
  - name: 'default'
    orgId: 1
    folder: ''
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
"""
    
    dashboard_provider_file = grafana_dir / 'dashboard.yml'
    with open(dashboard_provider_file, 'w') as f:
        f.write(dashboard_provider_content)
    
    print(f"✅ Created {dashboard_provider_file}")

def start_services():
    """Start Prometheus services using Docker Compose"""
    print("\n🚀 Starting Prometheus services...")
    
    try:
        subprocess.run(['docker-compose', 'up', '-d'], check=True)
        print("✅ Services started successfully")
        
        # Wait for services to be ready
        print("⏳ Waiting for services to be ready...")
        time.sleep(10)
        
        # Check service status
        check_service_status()
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start services: {e}")
        return False
    
    return True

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
    """Main setup function"""
    print("🚀 Kite-Trade Prometheus Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_docker():
        return False
    
    if not check_docker_compose():
        return False
    
    # Create configuration files
    print("\n📝 Creating configuration files...")
    create_docker_compose_file()
    create_alertmanager_config()
    create_grafana_provisioning()
    
    # Start services
    if start_services():
        print_access_info()
        
        print("\n✅ Setup completed successfully!")
        print("\n📚 Next steps:")
        print("1. Access Grafana at http://localhost:3000")
        print("2. Import your Kite-Trade dashboards")
        print("3. Start your Kite-Trade services with metrics endpoints")
        print("4. Configure alerts in Alertmanager if needed")
        
    else:
        print("\n❌ Setup failed. Please check the errors above.")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
