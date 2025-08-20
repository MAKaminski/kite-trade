#!/bin/bash
# Quick Docker Desktop Starter for macOS
# Simple bash script to start Docker Desktop

echo "🐳 Starting Docker Desktop..."

# Check if Docker is already running
if docker ps >/dev/null 2>&1; then
    echo "✅ Docker is already running!"
    docker --version
    exit 0
fi

# Try to start Docker Desktop on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    if [ -d "/Applications/Docker.app" ]; then
        echo "🍎 Starting Docker Desktop on macOS..."
        open -a Docker
        echo "⏳ Waiting for Docker to start..."
        
        # Wait for Docker to be ready (max 60 seconds)
        for i in {1..30}; do
            if docker ps >/dev/null 2>&1; then
                echo "✅ Docker is ready!"
                docker --version
                echo ""
                echo "🚀 You can now run:"
                echo "   python3 scripts/start_prometheus.py"
                echo "   python3 scripts/test_prometheus.py"
                exit 0
            fi
            echo "   Waiting... ($i/30)"
            sleep 2
        done
        
        echo "❌ Docker failed to start within 60 seconds"
        echo "   Please check Docker Desktop manually"
        exit 1
    else
        echo "❌ Docker Desktop not found at /Applications/Docker.app"
        echo "   Please install Docker Desktop from: https://www.docker.com/products/docker-desktop"
        exit 1
    fi
else
    echo "❌ This script is designed for macOS"
    echo "   Use: python3 scripts/launch_docker.py for cross-platform support"
    exit 1
fi
