# Kite-Trade Documentation

Welcome to the Kite-Trade system documentation. This directory contains comprehensive documentation for all aspects of the trading system.

## 📚 Documentation Index

### Core Documentation
- **[README.md](../README.md)** - Project overview and getting started guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design patterns
- **[SECURITY.md](SECURITY.md)** - Security considerations and best practices
- **[OBSERVABILITY.md](OBSERVABILITY.md)** - Monitoring, metrics, and logging framework
- **[GRAFANA_DEPLOYMENT.md](GRAFANA_DEPLOYMENT.md)** - Step-by-step Grafana deployment guide

### Additional Resources
- **[src/README_DEBUG_TERMINALS.md](../src/README_DEBUG_TERMINALS.md)** - Debug terminal setup and usage
- **[src/context.md](../src/context.md)** - Development context and notes

## 🚀 Quick Start

1. **Start Here**: [README.md](../README.md) - Project overview and setup
2. **Understand the System**: [ARCHITECTURE.md](ARCHITECTURE.md) - How everything works together
3. **Monitor Your System**: [OBSERVABILITY.md](OBSERVABILITY.md) - Set up Grafana monitoring
4. **Security**: [SECURITY.md](SECURITY.md) - Security best practices

## 🔧 Development

### Setting Up Grafana Monitoring
```bash
# Configure environment variables
export GRAFANA_URL="https://kitetrade.grafana.net"
export GRAFANA_API_KEY="your_api_key_here"
export ENVIRONMENT="production"
export HOSTNAME="kite-trade-system"

# Test configuration
python3 src/config/grafana_config.py
python3 src/config/grafana_dashboards.py

# Or use the setup script
python3 scripts/setup_grafana.py
```

### Running the System
```bash
# Start the trading system
python3 src/main.py

# Or use the auto-launcher
python3 src/auto_launch.py

# Install dependencies first
pip install -r config/requirements.txt
```

## 📊 Monitoring Dashboards

The system exports Grafana dashboards for:
- **Trading System Dashboard** - Main system health and performance
- **API Monitoring Dashboard** - Polygon.io API performance tracking

Import these JSON files into your Grafana instance:
- `grafana_dashboard_trading_system.json`
- `grafana_dashboard_api_monitoring.json`

## 📝 Contributing

When adding new documentation:
1. Place all `.md` files in this `/docs` directory
2. Keep the top level clean with only `README.md`
3. Update this index file to include new documentation
4. Follow the existing documentation style and format

## 🔍 Finding Information

- **System Overview**: [README.md](../README.md)
- **Technical Details**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Security**: [SECURITY.md](SECURITY.md)
- **Monitoring**: [OBSERVABILITY.md](OBSERVABILITY.md)
- **Debugging**: [src/README_DEBUG_TERMINALS.md](../src/README_DEBUG_TERMINALS.md)

---

*This documentation is maintained by the Kite-Trade development team.*
