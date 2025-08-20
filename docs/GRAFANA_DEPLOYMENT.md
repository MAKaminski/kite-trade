# Grafana Dashboard Deployment Guide

This guide covers deploying your Kite-Trade monitoring dashboards to Grafana Cloud.

## 🚨 Current Status

**API Key Permissions**: Your current API key has limited access (read-only health endpoint only).

**Dashboard Status**: Ready for deployment via manual import.

## 🚀 Deployment Options

### Option 1: Manual Import (Recommended for now)

1. **Access Your Grafana Instance**
   - Go to: [https://kitetrade.grafana.net](https://kitetrade.grafana.net)
   - Sign in with your Grafana credentials

2. **Import Trading System Dashboard**
   - Navigate to **Dashboards > Import**
   - Click **Upload JSON file**
   - Select: `data/grafana_dashboard_trading_system.json`
   - Click **Load**
   - Review settings and click **Import**

3. **Import API Monitoring Dashboard**
   - Repeat the process for: `data/grafana_dashboard_api_monitoring.json`
   - Both dashboards will be available in your Grafana instance

**Note**: The dashboard files are located in the `data/` directory of your project.

### Option 2: Fix API Key Permissions

1. **Create New API Key with Admin Role**
   - In Grafana, go to **Configuration > API Keys**
   - Click **Add API key**
   - Set **Name**: `kite-trade-admin`
   - Set **Role**: `Admin`
   - Set **Expiration**: Choose appropriate timeframe
   - Click **Add**

2. **Update Environment Variables**
   ```bash
   export GRAFANA_API_KEY="your_new_admin_api_key"
   ```

3. **Re-run Deployment Script**
   ```bash
   python3 scripts/deploy_grafana.py
   ```

## 📊 Dashboard Details

### Trading System Dashboard
- **Purpose**: Main system health and performance monitoring
- **Panels**: System health, API performance, trade signals, error rates
- **Refresh Rate**: 5 seconds
- **Data Sources**: Requires Prometheus/Loki setup

### API Monitoring Dashboard
- **Purpose**: Polygon.io API performance tracking
- **Panels**: API call volume, response times, error rates
- **Refresh Rate**: 5 seconds
- **Data Sources**: Requires Prometheus setup

## 🔧 Data Source Setup

### Prometheus (for Metrics)
1. **Add Prometheus Data Source**
   - Go to **Configuration > Data Sources**
   - Click **Add data source**
   - Select **Prometheus**
   - Set **URL**: Your Prometheus endpoint
   - Click **Save & Test**

### Loki (for Logs)
1. **Add Loki Data Source**
   - Go to **Configuration > Data Sources**
   - Click **Add data source**
   - Select **Loki**
   - Set **URL**: Your Loki endpoint
   - Click **Save & Test**

## 🧪 Testing Your Deployment

### 1. Verify Dashboards Are Imported
- Check **Dashboards** section for your new dashboards
- Verify all panels are visible (may show "No data" initially)

### 2. Test Data Flow
```bash
# Start your trading system
python3 src/main.py

# Check logs for Grafana integration
tail -f logs/*.log
```

### 3. Verify Metrics in Grafana
- Open your dashboards
- Check that data is flowing
- Verify panel queries are working

## 🚨 Troubleshooting

### Common Issues

#### "No Data" in Panels
- **Cause**: Data sources not configured or no data flowing
- **Solution**: Set up Prometheus/Loki data sources

#### Dashboard Import Fails
- **Cause**: JSON file format issues or permissions
- **Solution**: Check file format and Grafana user permissions

#### API Key Permission Errors
- **Cause**: Limited API key scope
- **Solution**: Create new API key with Admin role

### Getting Help

1. **Check Logs**: Review application logs for errors
2. **Verify Configuration**: Ensure environment variables are set
3. **Test Connectivity**: Use the test scripts in `scripts/` directory
4. **Review Documentation**: See [docs/OBSERVABILITY.md](OBSERVABILITY.md)

## 📈 Next Steps

### After Successful Deployment

1. **Customize Dashboards**
   - Adjust panel layouts and queries
   - Add custom alerts and thresholds
   - Configure notification channels

2. **Set Up Alerts**
   - Create alert rules for critical metrics
   - Configure notification policies
   - Test alert delivery

3. **Scale Monitoring**
   - Add more data sources
   - Create additional dashboards
   - Implement log aggregation

## 🔗 Useful Links

- **Grafana Instance**: [https://kitetrade.grafana.net](https://kitetrade.grafana.net)
- **Documentation**: [docs/README.md](README.md)
- **Observability Guide**: [docs/OBSERVABILITY.md](OBSERVABILITY.md)
- **Architecture**: [docs/ARCHITECTURE.md](ARCHITECTURE.md)

---

*This guide will be updated as your monitoring setup evolves.*
