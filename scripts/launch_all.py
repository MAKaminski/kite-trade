#!/usr/bin/env python3
"""
Complete Kite-Trade Monitoring Stack Launcher
Starts Docker Desktop, sets up Prometheus, and launches all monitoring services
"""

import os
import sys
import time
import subprocess
from pathlib import Path

def run_script(script_name: str, description: str) -> bool:
    """Run a Python script and return success status"""
    print(f"\n🚀 {description}...")
    print("=" * 60)
    
    try:
        result = subprocess.run([sys.executable, f'scripts/{script_name}'], check=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print(f"❌ Script not found: scripts/{script_name}")
        return False

def check_prerequisites():
    """Check if all required scripts are available"""
    required_scripts = [
        'launch_docker.py',
        'setup_prometheus_simple.py',
        'start_prometheus.py',
        'test_prometheus.py'
    ]
    
    missing_scripts = []
    for script in required_scripts:
        if not Path(f'scripts/{script}').exists():
            missing_scripts.append(script)
    
    if missing_scripts:
        print("❌ Missing required scripts:")
        for script in missing_scripts:
            print(f"   - scripts/{script}")
        return False
    
    return True

def print_welcome():
    """Print welcome message"""
    print("🎯 Kite-Trade Complete Monitoring Stack Launcher")
    print("=" * 60)
    print("This script will:")
    print("  1. 🐳 Start Docker Desktop")
    print("  2. 📝 Set up Prometheus configuration")
    print("  3. 🚀 Launch monitoring services (Prometheus, Grafana, Alertmanager)")
    print("  4. 🧪 Test the complete setup")
    print()

def print_completion_info():
    """Print completion information"""
    print("\n🎉 Complete Monitoring Stack is Ready!")
    print("=" * 60)
    
    print("\n🌐 Access Your Services:")
    print("  📊 Prometheus:   http://localhost:9090")
    print("  📈 Grafana:      http://localhost:3000 (admin/admin)")
    print("  🚨 Alertmanager: http://localhost:9093")
    
    print("\n🔧 Kite-Trade Metrics Endpoints:")
    print("  🏠 Main System:    http://localhost:8000/metrics")
    print("  🔌 API Service:    http://localhost:8001/metrics")
    print("  📊 Trading Service: http://localhost:8002/metrics")
    print("  💾 Data Service:   http://localhost:8003/metrics")
    
    print("\n📚 What You Can Do Now:")
    print("  • Import dashboards in Grafana")
    print("  • Start your Kite-Trade services with metrics collection")
    print("  • View real-time metrics and alerts")
    print("  • Create custom dashboards for your trading strategies")
    
    print("\n🔧 Management Commands:")
    print("  • Stop services:    docker-compose down")
    print("  • View logs:        docker-compose logs")
    print("  • Restart services: docker-compose restart")

def main():
    """Main launcher function"""
    print_welcome()
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites check failed")
        return False
    
    # Step 1: Launch Docker Desktop
    if not run_script('launch_docker.py', 'Starting Docker Desktop'):
        print("\n⚠️  Docker startup failed. You may need to start Docker Desktop manually.")
        print("   Once Docker is running, you can continue with:")
        print("   python3 scripts/setup_prometheus_simple.py")
        print("   python3 scripts/start_prometheus.py")
        return False
    
    # Step 2: Setup Prometheus configuration (if not already done)
    if not Path('docker-compose.yml').exists():
        if not run_script('setup_prometheus_simple.py', 'Setting up Prometheus configuration'):
            return False
    else:
        print("\n✅ Prometheus configuration already exists")
    
    # Step 3: Start Prometheus services
    if not run_script('start_prometheus.py', 'Starting Prometheus monitoring stack'):
        print("\n⚠️  Service startup failed. You can try manually with:")
        print("   docker-compose up -d")
        return False
    
    # Step 4: Test the complete setup
    print("\n⏳ Waiting a moment for services to fully initialize...")
    time.sleep(5)
    
    if not run_script('test_prometheus.py', 'Testing complete monitoring setup'):
        print("\n⚠️  Some tests failed, but basic services should be running")
        print("   Check individual services at their URLs")
    
    # Print completion information
    print_completion_info()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        
        if success:
            print("\n🎯 Setup completed successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  Setup completed with some issues")
            print("   Check the output above for troubleshooting steps")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
