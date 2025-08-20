#!/bin/bash
# Start all metrics servers for Kite-Trade System

echo "🚀 Starting Kite-Trade Metrics Servers..."

# Kill any existing servers
pkill -f "standalone_metrics_server"

# Wait a moment
sleep 2

# Start each server in background
echo "Starting kite-trade-system on port 8000..."
nohup python3 src/metrics_server.py kite-trade-system 8000 > server_8000.log 2>&1 &

echo "Starting kite-trade-api on port 8001..."
nohup python3 src/metrics_server.py kite-trade-api 8001 > server_8001.log 2>&1 &

echo "Starting kite-trade-trading on port 8002..."
nohup python3 src/metrics_server.py kite-trade-trading 8002 > server_8002.log 2>&1 &

echo "Starting kite-trade-data on port 8003..."
nohup python3 src/metrics_server.py kite-trade-data 8003 > server_8003.log 2>&1 &

# Wait for servers to start
echo "Waiting for servers to start..."
sleep 5

# Check status
echo ""
echo "📊 Server Status:"
echo "=================="

for port in 8000 8001 8002 8003; do
    if curl -s http://localhost:$port/metrics > /dev/null 2>&1; then
        metrics_count=$(curl -s http://localhost:$port/metrics | wc -l)
        echo "✅ Port $port: UP ($metrics_count metrics)"
    else
        echo "❌ Port $port: DOWN"
    fi
done

echo ""
echo "🎯 All servers should now be accessible to Prometheus!"
echo "Check Prometheus targets at: http://localhost:9090/targets"
