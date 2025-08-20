#!/usr/bin/env python3
"""
Grafana Dashboard Configurations for Kite-Trade System
Pre-configured dashboards for monitoring trading system performance
"""

import json
from typing import Dict, Any

def get_trading_system_dashboard() -> Dict[str, Any]:
    """Get the main trading system dashboard configuration"""
    return {
        "dashboard": {
            "title": "Kite-Trade System Dashboard",
            "description": "Real-time monitoring of QQQ trading system performance",
            "tags": ["trading", "python", "polygon", "signals"],
            "timezone": "browser",
            "panels": [
                {
                    "title": "System Health Overview",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "count({service=~\".*\"})",
                            "legendFormat": "Active Services"
                        }
                    ],
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "mappings": [],
                            "thresholds": {
                                "steps": [
                                    {"color": "red", "value": None},
                                    {"color": "green", "value": 5}
                                ]
                            }
                        }
                    },
                    "gridPos": {"h": 8, "w": 6, "x": 0, "y": 0}
                },
                {
                    "title": "API Response Times",
                    "type": "timeseries",
                    "targets": [
                        {
                            "expr": "rate(api_response_time_sum[5m]) / rate(api_response_time_count[5m])",
                            "legendFormat": "{{service}} - {{endpoint}}"
                        }
                    ],
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "custom": {
                                "axisLabel": "Response Time (seconds)",
                                "axisPlacement": "auto",
                                "barAlignment": 0,
                                "drawStyle": "line",
                                "fillOpacity": 10,
                                "gradientMode": "none",
                                "hideFrom": {"legend": False, "tooltip": False, "vis": False},
                                "lineInterpolation": "linear",
                                "lineWidth": 1,
                                "pointSize": 5,
                                "scaleDistribution": {"type": "linear"},
                                "showPoints": "never",
                                "spanNulls": False,
                                "stacking": {"group": "A", "mode": "none"},
                                "thresholdsStyle": {"mode": "off"}
                            }
                        }
                    },
                    "gridPos": {"h": 8, "w": 12, "x": 6, "y": 0}
                },
                {
                    "title": "Trade Signals",
                    "type": "timeseries",
                    "targets": [
                        {
                            "expr": "increase(trade_signals_total[5m])",
                            "legendFormat": "{{signal_type}} - {{ticker}}"
                        }
                    ],
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "custom": {
                                "axisLabel": "Signals per 5 minutes",
                                "drawStyle": "bars",
                                "fillOpacity": 80,
                                "lineWidth": 1,
                                "pointSize": 5,
                                "scaleDistribution": {"type": "linear"},
                                "showPoints": "never",
                                "spanNulls": False,
                                "stacking": {"group": "A", "mode": "normal"}
                            }
                        }
                    },
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8}
                },
                {
                    "title": "Error Rate",
                    "type": "timeseries",
                    "targets": [
                        {
                            "expr": "rate(log_entries_total{level=\"error\"}[5m])",
                            "legendFormat": "{{service}} - Errors"
                        }
                    ],
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "custom": {
                                "axisLabel": "Errors per second",
                                "drawStyle": "line",
                                "fillOpacity": 10,
                                "lineWidth": 2,
                                "pointSize": 5,
                                "scaleDistribution": {"type": "linear"},
                                "showPoints": "never",
                                "spanNulls": False,
                                "thresholdsStyle": {"mode": "area"}
                            },
                            "thresholds": {
                                "steps": [
                                    {"color": "green", "value": None},
                                    {"color": "yellow", "value": 0.1},
                                    {"color": "red", "value": 1.0}
                                ]
                            }
                        }
                    },
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8}
                },
                {
                    "title": "Service Status",
                    "type": "table",
                    "targets": [
                        {
                            "expr": "group by(service) (count_over_time(log_entries_total[5m]))",
                            "legendFormat": "{{service}}"
                        }
                    ],
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "custom": {
                                "align": "auto",
                                "cellOptions": {
                                    "type": "auto"
                                },
                                "inspect": False
                            },
                            "mappings": [],
                            "thresholds": {
                                "steps": [
                                    {"color": "red", "value": None},
                                    {"color": "green", "value": 1}
                                ]
                            }
                        }
                    },
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16}
                }
            ],
            "time": {
                "from": "now-1h",
                "to": "now"
            },
            "refresh": "5s"
        }
    }

def get_api_monitoring_dashboard() -> Dict[str, Any]:
    """Get API monitoring dashboard configuration"""
    return {
        "dashboard": {
            "title": "API Performance Monitoring",
            "description": "Monitor Polygon.io API performance and rate limiting",
            "tags": ["api", "polygon", "performance", "monitoring"],
            "panels": [
                {
                    "title": "API Call Volume",
                    "type": "timeseries",
                    "targets": [
                        {
                            "expr": "rate(api_calls_total[5m])",
                            "legendFormat": "{{endpoint}} - {{method}}"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0}
                },
                {
                    "title": "Response Time Distribution",
                    "type": "heatmap",
                    "targets": [
                        {
                            "expr": "rate(api_response_time_bucket[5m])",
                            "legendFormat": "{{le}}"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0}
                },
                {
                    "title": "Error Rate by Endpoint",
                    "type": "timeseries",
                    "targets": [
                        {
                            "expr": "rate(api_calls_total{status_code=~\".*[45].*\"}[5m])",
                            "legendFormat": "{{endpoint}} - {{status_code}}"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8}
                }
            ]
        }
    }

def export_dashboard_configs():
    """Export dashboard configurations to JSON files"""
    dashboards = {
        "trading_system": get_trading_system_dashboard(),
        "api_monitoring": get_api_monitoring_dashboard()
    }
    
    for name, config in dashboards.items():
        filename = f"grafana_dashboard_{name}.json"
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✅ Exported {filename}")
    
    print("\n📊 Dashboard Import Instructions:")
    print("1. In Grafana Cloud, go to Dashboards > Import")
    print("2. Upload the JSON files above")
    print("3. Configure data sources if needed")
    print("4. Save and start monitoring!")

if __name__ == "__main__":
    export_dashboard_configs()
