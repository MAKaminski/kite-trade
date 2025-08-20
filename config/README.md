# Configuration Directory

This directory contains all configuration files and environment settings for the Kite-Trade system.

## 📁 Contents

### Environment Files
- **`.env`** - Main environment configuration (contains sensitive data)
- **`.env.example`** - Template for environment configuration
- **`.env.grafana`** - Grafana-specific environment configuration

### Project Configuration
- **`.gitignore`** - Git ignore patterns for the project
- **`requirements.txt`** - Python package dependencies

## 🔧 Usage

### Setting Up Environment
```bash
# Copy the example configuration
cp .env.example .env

# Edit with your actual values
nano .env
```

### Required Environment Variables
```bash
# Polygon.io API
POLYGON_API_KEY=your_api_key_here

# Grafana Cloud
GRAFANA_URL=https://kitetrade.grafana.net
GRAFANA_API_KEY=your_grafana_api_key

# System Configuration
ENVIRONMENT=production
HOSTNAME=kite-trade-system
```

## ⚠️ Security Notes

- **Never commit `.env` files** to version control
- **Keep API keys secure** and rotate them regularly
- **Use `.env.example`** as a template for team members

## 📚 Related Documentation

- [Main README](../README.md) - Project overview
- [docs/OBSERVABILITY.md](../docs/OBSERVABILITY.md) - Grafana setup guide
