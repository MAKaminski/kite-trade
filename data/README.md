# Data Directory

This directory contains all data files, databases, and exported configurations for the Kite-Trade system.

## 📁 Contents

### Database Files
- **`data.db`** - Main SQLite database containing market data and trading signals
- **`data_backup.db`** - Backup database (if exists)

### Grafana Dashboards
- **`grafana_dashboard_trading_system.json`** - Main trading system monitoring dashboard
- **`grafana_dashboard_api_monitoring.json`** - API performance monitoring dashboard

## 🔧 Usage

### Database Management
```bash
# View database contents
sqlite3 data.db ".tables"
sqlite3 data.db "SELECT * FROM market_data LIMIT 5;"

# Backup database
cp data.db data_backup_$(date +%Y%m%d_%H%M%S).db
```

### Grafana Dashboard Import
1. Go to your Grafana instance: https://kitetrade.grafana.net
2. Navigate to **Dashboards > Import**
3. Upload the JSON files from this directory
4. Configure data sources if needed
5. Save and start monitoring

## 📊 Data Structure

### Market Data Tables
- **`market_data`** - Historical price and volume data
- **`trading_signals`** - Generated buy/sell signals
- **`system_metrics`** - Performance and health metrics

### Dashboard Features
- **Real-time monitoring** of trading system performance
- **API response times** and success rates
- **Trade signal generation** and accuracy
- **System health** and resource utilization

## 🚨 Important Notes

- **Database files** can grow large over time
- **Regular backups** are recommended
- **Dashboard JSONs** are templates - customize for your needs
- **Never commit** database files to version control

## 📚 Related Documentation

- [docs/OBSERVABILITY.md](../docs/OBSERVABILITY.md) - Complete monitoring setup
- [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) - Data flow and storage design
