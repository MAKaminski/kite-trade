#!/bin/bash
# Import All Grafana Dashboards
# One-command import of all dashboard JSON files

echo "🚀 Importing All Grafana Dashboards..."
echo "======================================"

# Check if we're in the right directory
if [ ! -f "scripts/import_all_dashboards.py" ]; then
    echo "❌ Please run this script from the kite-trade root directory"
    exit 1
fi

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "📦 Activating virtual environment..."
    source venv_py310/bin/activate
fi

# Check if environment variables are set
if [ -z "$GRAFANA_URL" ] || [ -z "$GRAFANA_API_KEY" ]; then
    echo "❌ Grafana environment variables not set!"
    echo "   Set these first:"
    echo "   export GRAFANA_URL=https://your-instance.grafana.net"
    echo "   export GRAFANA_API_KEY=your_api_key_here"
    echo ""
    echo "   Or check your .env file"
    exit 1
fi

echo "✅ Environment variables found"
echo "✅ Virtual environment active"
echo ""

# Run the import script
python3 scripts/import_all_dashboards.py

echo ""
echo "🎯 Dashboard import complete!"
echo "Check Grafana at: $GRAFANA_URL"
