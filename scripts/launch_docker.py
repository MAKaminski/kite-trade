#!/usr/bin/env python3
"""
Docker Desktop Launcher for Kite-Trade System
Automatically starts Docker Desktop and waits for it to be ready
"""

import os
import sys
import time
import subprocess
import platform
from pathlib import Path

def is_docker_running():
    """Check if Docker daemon is running"""
    try:
        result = subprocess.run(['docker', 'ps'], 
                              capture_output=True, text=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def start_docker_desktop():
    """Start Docker Desktop based on the operating system"""
    system = platform.system().lower()
    
    if system == 'darwin':  # macOS
        return start_docker_macos()
    elif system == 'windows':
        return start_docker_windows()
    elif system == 'linux':
        return start_docker_linux()
    else:
        print(f"❌ Unsupported operating system: {system}")
        return False

def start_docker_macos():
    """Start Docker Desktop on macOS"""
    print("🍎 Detected macOS - Starting Docker Desktop...")
    
    # Common Docker Desktop paths on macOS
    docker_paths = [
        '/Applications/Docker.app',
        '/System/Applications/Docker.app',
        '~/Applications/Docker.app'
    ]
    
    docker_app = None
    for path in docker_paths:
        expanded_path = os.path.expanduser(path)
        if os.path.exists(expanded_path):
            docker_app = expanded_path
            break
    
    if not docker_app:
        print("❌ Docker Desktop not found in common locations.")
        print("   Please install Docker Desktop from: https://www.docker.com/products/docker-desktop")
        print("   Common installation paths:")
        for path in docker_paths:
            print(f"   - {path}")
        return False
    
    try:
        # Use 'open' command to start Docker Desktop
        subprocess.run(['open', docker_app], check=True)
        print(f"✅ Started Docker Desktop from: {docker_app}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start Docker Desktop: {e}")
        return False

def start_docker_windows():
    """Start Docker Desktop on Windows"""
    print("🪟 Detected Windows - Starting Docker Desktop...")
    
    # Common Docker Desktop paths on Windows
    docker_paths = [
        'C:\\Program Files\\Docker\\Docker\\Docker Desktop.exe',
        'C:\\Program Files (x86)\\Docker\\Docker\\Docker Desktop.exe',
        os.path.expanduser('~\\AppData\\Local\\Docker\\Docker Desktop.exe')
    ]
    
    docker_exe = None
    for path in docker_paths:
        if os.path.exists(path):
            docker_exe = path
            break
    
    if not docker_exe:
        print("❌ Docker Desktop not found in common locations.")
        print("   Please install Docker Desktop from: https://www.docker.com/products/docker-desktop")
        return False
    
    try:
        subprocess.Popen([docker_exe])
        print(f"✅ Started Docker Desktop from: {docker_exe}")
        return True
    except Exception as e:
        print(f"❌ Failed to start Docker Desktop: {e}")
        return False

def start_docker_linux():
    """Start Docker on Linux"""
    print("🐧 Detected Linux - Starting Docker service...")
    
    try:
        # Try systemctl first (most modern Linux distributions)
        result = subprocess.run(['sudo', 'systemctl', 'start', 'docker'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Started Docker service using systemctl")
            return True
        
        # Try service command as fallback
        result = subprocess.run(['sudo', 'service', 'docker', 'start'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Started Docker service using service command")
            return True
        
        print("❌ Failed to start Docker service")
        print("   Please start Docker manually:")
        print("   sudo systemctl start docker")
        print("   or")
        print("   sudo service docker start")
        return False
        
    except Exception as e:
        print(f"❌ Failed to start Docker: {e}")
        return False

def wait_for_docker():
    """Wait for Docker to be ready"""
    print("⏳ Waiting for Docker to be ready...")
    
    max_attempts = 30  # Wait up to 30 attempts (about 1 minute)
    attempt = 0
    
    while attempt < max_attempts:
        if is_docker_running():
            print("✅ Docker is ready!")
            return True
        
        attempt += 1
        print(f"   Attempt {attempt}/{max_attempts} - Docker not ready yet...")
        time.sleep(2)  # Wait 2 seconds between attempts
    
    print("❌ Docker failed to start within the expected time")
    print("   Please check Docker Desktop manually and try again")
    return False

def print_status():
    """Print current Docker status"""
    print("\n🔍 Docker Status Check:")
    print("=" * 50)
    
    # Check if docker command is available
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker CLI: {result.stdout.strip()}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker CLI: Not found")
        return False
    
    # Check if Docker daemon is running
    if is_docker_running():
        print("✅ Docker Daemon: Running")
        
        # Get Docker info
        try:
            result = subprocess.run(['docker', 'info', '--format', '{{.ServerVersion}}'], 
                                  capture_output=True, text=True, check=True)
            print(f"✅ Docker Server: {result.stdout.strip()}")
        except subprocess.CalledProcessError:
            print("⚠️  Docker Server: Unknown version")
        
        return True
    else:
        print("❌ Docker Daemon: Not running")
        return False

def main():
    """Main function"""
    print("🚀 Kite-Trade Docker Launcher")
    print("=" * 50)
    
    # First check if Docker is already running
    if is_docker_running():
        print("✅ Docker is already running!")
        print_status()
        return True
    
    print("🔧 Docker is not running - attempting to start...")
    
    # Try to start Docker Desktop
    if not start_docker_desktop():
        print("\n❌ Failed to start Docker Desktop automatically")
        print("\n📚 Manual startup instructions:")
        system = platform.system().lower()
        if system == 'darwin':
            print("   • Open Applications folder")
            print("   • Double-click Docker.app")
            print("   • Wait for Docker to start (whale icon in menu bar)")
        elif system == 'windows':
            print("   • Press Windows key + R")
            print("   • Type 'Docker Desktop' and press Enter")
            print("   • Wait for Docker to start")
        else:
            print("   • Run: sudo systemctl start docker")
            print("   • Or: sudo service docker start")
        
        return False
    
    # Wait for Docker to be ready
    if not wait_for_docker():
        return False
    
    # Print final status
    print_status()
    
    print("\n🎉 Docker is ready!")
    print("\n📚 Next steps:")
    print("1. Start Prometheus services: python3 scripts/start_prometheus.py")
    print("2. Test your setup: python3 scripts/test_prometheus.py")
    print("3. Access Grafana: http://localhost:3000 (admin/admin)")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Docker launch interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
