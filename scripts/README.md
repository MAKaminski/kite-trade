# Scripts Directory

This directory contains utility scripts and setup tools for the Kite-Trade system.

## 📁 Contents

### Setup Scripts
- **`setup_grafana.py`** - Grafana Cloud configuration and testing script

## 🔧 Usage

### Grafana Setup
```bash
# Run the Grafana setup script
python3 scripts/setup_grafana.py

# This will:
# 1. Check your Grafana configuration
# 2. Test connectivity to Grafana Cloud
# 3. Export dashboard configurations
# 4. Provide setup instructions
```

### Environment Setup
```bash
# Set Grafana environment variables
export GRAFANA_URL="https://kitetrade.grafana.net"
export GRAFANA_API_KEY="your_api_key_here"
export ENVIRONMENT="production"
export HOSTNAME="kite-trade-system"

# Test configuration
python3 src/config/grafana_config.py
```

## 🚀 Quick Start

1. **Configure Environment**: Set Grafana credentials in `config/.env`
2. **Run Setup**: Execute `python3 scripts/setup_grafana.py`
3. **Import Dashboards**: Use the exported JSON files in Grafana
4. **Start Monitoring**: Run your trading system

## 📊 What Gets Created

- **Dashboard JSON files** in the `data/` directory
- **Configuration validation** and testing
- **Setup instructions** and troubleshooting

## 🔍 Troubleshooting

### Common Issues
- **Environment variables not set**: Check `config/.env` file
- **Grafana connection failed**: Verify API key and URL
- **Dashboard export failed**: Check file permissions

### Getting Help
- Check [docs/OBSERVABILITY.md](../docs/OBSERVABILITY.md) for detailed setup
- Review [docs/README.md](../docs/README.md) for complete documentation
- Ensure all dependencies are installed: `pip install -r config/requirements.txt`

## 📚 Related Documentation

- [docs/OBSERVABILITY.md](../docs/OBSERVABILITY.md) - Complete monitoring setup
- [config/README.md](../config/README.md) - Configuration management
- [data/README.md](../data/README.md) - Dashboard and data files
