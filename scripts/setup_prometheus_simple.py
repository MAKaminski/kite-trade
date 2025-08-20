#!/usr/bin/env python3
"""
Simple Prometheus Setup Script for Kite-Trade System
Sets up configuration files without requiring Docker to be running
"""

import os
import sys
import subprocess
from pathlib import Path

def check_docker():
    """Check if Docker is available (but don't require it to be running)"""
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
    compose_content = """services:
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

def print_next_steps():
    """Print next steps for the user"""
    print("\n📚 Next Steps:")
    print("=" * 50)
    print("1. Start Docker Desktop (if not already running)")
    print("2. Run: docker-compose up -d")
    print("3. Wait for services to start (about 10-15 seconds)")
    print("4. Test your setup: python3 scripts/test_prometheus.py")
    print("5. Access services:")
    print("   • Prometheus: http://localhost:9090")
    print("   • Grafana: http://localhost:3000 (admin/admin)")
    print("   • Alertmanager: http://localhost:9093")
    print("\n🔧 If you encounter issues:")
    print("   • Check Docker is running: docker ps")
    print("   • View logs: docker-compose logs")
    print("   • Restart services: docker-compose restart")

def main():
    """Main setup function"""
    print("🚀 Kite-Trade Prometheus Setup (Simple)")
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
    
    print("\n✅ Configuration files created successfully!")
    print("\n⚠️  Note: Docker services are NOT started automatically.")
    print("   This allows you to review the configuration first.")
    
    print_next_steps()
    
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
