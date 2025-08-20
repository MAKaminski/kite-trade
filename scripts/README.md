# Scripts Directory

This directory contains utility scripts and setup tools for the Kite-Trade system.

## 🚀 Quick Start Scripts

### **Import All Grafana Dashboards**
```bash
# One-command import of all 6 dashboards
./scripts/import_dashboards.sh

# Or run the Python script directly
python3 scripts/import_all_dashboards.py
```

**What it does:**
- Automatically imports all 6 Grafana dashboard JSON files
- Imports in priority order (Professional → Trading System → Trading Signals → API Monitoring → Logs)
- Updates existing dashboards instead of creating duplicates
- Provides real-time progress and error reporting

**Prerequisites:**
```bash
export GRAFANA_URL=https://your-instance.grafana.net
export GRAFANA_API_KEY=your_api_key_here
```

### **Start All Metrics Servers**
```bash
# Start all 4 metrics servers (ports 8000-8003)
./src/start_all_metrics_servers.sh
```

**What it does:**
- Launches metrics servers on ports 8000-8003
- Each server exposes Prometheus metrics at `/metrics`
- Matches your Prometheus configuration exactly
- Generates 37+ metrics per server (148+ total metrics)

## 🔧 Setup and Configuration Scripts

### **Grafana Setup**
- `setup_grafana.py` - Initial Grafana Cloud setup and configuration
- `deploy_grafana.py` - Deploy dashboards to Grafana instance
- `test_grafana_integration.py` - Test Grafana connectivity and permissions

### **System Testing**
- `test_simple_logging.py` - Test basic logging functionality
- `test_grafana_permissions.py` - Verify API key permissions

### **Environment Management**
- `launch_all.py` - Launch all system components

## 📊 Dashboard Import Order

The import script processes dashboards in this priority order:

1. **Professional Dashboard** - Comprehensive system overview
2. **Trading System Dashboard** - Real-time QQQ trading monitoring
3. **Trading Signals Dashboard** - Signal analysis and performance
4. **API Monitoring Dashboard** - Polygon.io API performance
5. **Basic Logs Dashboard** - Simple log monitoring
6. **Simple Logs Dashboard** - Log debugging and analysis

## 🎯 Usage Examples

### **Import Dashboards for First Time**
```bash
# Set your Grafana credentials
export GRAFANA_URL=https://kitetrade.grafana.net
export GRAFANA_API_KEY=your_api_key_here

# Import all dashboards
./scripts/import_dashboards.sh
```

### **Update Existing Dashboards**
```bash
# Run the same command - it will update existing dashboards
./scripts/import_dashboards.sh
```

### **Start Metrics Collection**
```bash
# Start all metrics servers
./src/start_all_metrics_servers.sh

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

## 🔍 Troubleshooting

### **Import Fails**
- Check `GRAFANA_URL` and `GRAFANA_API_KEY` environment variables
- Verify Grafana instance is running and accessible
- Check API key permissions (needs `Editor` or `Admin` role)

### **Metrics Servers Won't Start**
- Check if ports 8000-8003 are already in use
- Verify Python virtual environment is activated
- Check for missing dependencies: `pip install prometheus_client psutil`

### **Prometheus Can't Scrape**
- Verify metrics servers are running: `ps aux | grep metrics_server`
- Check server endpoints: `curl http://localhost:8000/metrics`
- Verify Prometheus configuration in `config/prometheus.yml`

## 📚 Related Documentation

- **Observability**: `docs/OBSERVABILITY.md`
- **Grafana Setup**: `docs/GRAFANA_DEPLOYMENT.md`
- **Prometheus Config**: `config/prometheus.yml`
