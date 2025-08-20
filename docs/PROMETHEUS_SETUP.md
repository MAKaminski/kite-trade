# Prometheus Setup Guide for Kite-Trade

This guide covers setting up Prometheus monitoring for your Kite-Trade system, replacing the previous Loki-based logging approach with comprehensive metrics collection.

## 🎯 Overview

The new monitoring architecture focuses on **Prometheus metrics** instead of centralized logging, providing:
- **Real-time metrics collection** from all Kite-Trade services
- **Performance monitoring** with custom business metrics
- **Alerting capabilities** through Prometheus Alertmanager
- **Beautiful dashboards** in Grafana
- **Local metrics endpoints** for easy Prometheus scraping

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Kite-Trade    │    │   Prometheus    │    │     Grafana     │
│     Services    │───▶│   (Port 9090)   │───▶│   (Port 3000)   │
│                 │    │                 │    │                 │
│ • Main System   │    │ • Metrics Store │    │ • Dashboards    │
│ • API Service   │    │ • Alert Rules   │    │ • Alerts        │
│ • Trading Svc   │    │ • Recording     │    │ • Visualization │
│ • Data Service  │    │   Rules         │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Metrics HTTP   │    │  Alertmanager   │    │   Local Logs    │
│   Endpoints     │    │   (Port 9093)   │    │                 │
│                 │    │                 │    │                 │
│ • /metrics      │    │ • Alert Routing │    │ • File-based    │
│ • /health       │    │ • Notifications │    │ • Structured    │
│ • /             │    │ • Silencing     │    │ • Rotated       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### 1. Prerequisites

- **Docker** and **Docker Compose** installed
- **Python 3.8+** with required packages
- **Ports available**: 8000-8003 (metrics), 9090 (Prometheus), 9093 (Alertmanager), 3000 (Grafana)

### 2. Install Dependencies

```bash
# Install Python packages
pip install -r config/requirements.txt

# Verify Prometheus client
python -c "import prometheus_client; print('✅ Prometheus client ready')"
```

### 3. Run Setup Script

```bash
# Run the automated setup
python3 scripts/setup_prometheus.py
```

This will:
- Create Docker Compose configuration
- Set up Prometheus, Alertmanager, and Grafana
- Configure data sources and provisioning
- Start all services

### 4. Verify Installation

```bash
# Check service status
curl http://localhost:9090/-/healthy  # Prometheus
curl http://localhost:9093/-/healthy  # Alertmanager  
curl http://localhost:3000/api/health # Grafana
```

## 📊 Metrics Collection

### Service Metrics Endpoints

Each Kite-Trade service exposes metrics on its own port:

| Service | Port | Endpoint | Description |
|---------|------|----------|-------------|
| Main System | 8000 | `/metrics` | System-wide metrics |
| API Service | 8001 | `/metrics` | API performance metrics |
| Trading Service | 8002 | `/metrics` | Trading strategy metrics |
| Data Service | 8003 | `/metrics` | Data processing metrics |

### Available Metrics

#### API Metrics
- `api_calls_total` - Total API calls by endpoint/method/status
- `api_response_time_seconds` - Response time histograms
- `api_response_size_bytes` - Response size distribution
- `api_rate_limit_remaining` - Remaining API calls
- `api_errors_total` - Error counts by type

#### Service Metrics
- `service_calls_total` - Service operation counts
- `service_execution_time_seconds` - Operation duration
- `service_health_status` - Service health (1=healthy, 0=unhealthy)
- `service_uptime_seconds` - Service uptime

#### Trading Metrics
- `trade_signals_total` - Generated trade signals
- `signal_accuracy` - Signal accuracy scores
- `trade_execution_latency_seconds` - Signal-to-execution time
- `data_freshness_seconds` - Market data freshness
- `data_quality_score` - Data quality assessment

#### System Metrics
- `memory_usage_bytes` - Memory consumption
- `cpu_usage_percent` - CPU utilization
- `disk_usage_bytes` - Disk space usage
- `database_connections` - Database connection counts
- `database_query_duration_seconds` - Query performance

#### Business Metrics
- `strategy_performance` - Trading strategy metrics
- `risk_metrics` - Risk management indicators
- `market_volatility` - Market volatility measures
- `trend_strength` - Technical indicator scores

## 🔧 Configuration

### Prometheus Configuration

The main configuration is in `config/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'kite-trade-system'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s
```

### Recording Rules

Pre-computed metrics in `config/rules/kite_trade_rules.yml`:

```yaml
groups:
  - name: kite_trade_recording_rules
    rules:
      - record: api_success_rate
        expr: rate(api_calls_total{status_code!~"5.."}[5m]) / rate(api_calls_total[5m])
```

### Alertmanager Configuration

Alert routing in `config/alertmanager.yml`:

```yaml
route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'web.hook'
```

## 📈 Grafana Dashboards

### Auto-Provisioned Data Sources

- **Prometheus**: `http://prometheus:9090` (auto-configured)
- **Default credentials**: `admin` / `admin`

### Dashboard Import

1. **Access Grafana**: http://localhost:3000
2. **Import Dashboards**: Use the JSON files in `data/` directory
3. **Verify Data**: Check that Prometheus data source is working

### Recommended Dashboards

- **Trading System Overview**: System health and performance
- **API Monitoring**: API performance and error rates
- **Trading Performance**: Signal accuracy and execution metrics
- **System Resources**: CPU, memory, and disk usage

## 🚨 Alerting

### Alert Rules

Prometheus alert rules are defined in `config/rules/kite_trade_rules.yml`:

```yaml
groups:
  - name: kite_trade_alerts
    rules:
      - alert: HighErrorRate
        expr: rate(api_errors_total[5m]) > 0.1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High API error rate detected"
```

### Alert Severity Levels

- **Critical (P0)**: System down, data pipeline failure
- **High (P1)**: High error rates, slow response times
- **Medium (P2)**: Performance degradation, resource pressure
- **Low (P3)**: Warning thresholds, info notifications

## 🧪 Testing

### Test Metrics Collection

```bash
# Start a test metrics server
python3 src/utils/metrics_server.py

# In another terminal, check metrics
curl http://localhost:8000/metrics
```

### Test Prometheus Scraping

1. **Check Targets**: http://localhost:9090/targets
2. **Verify Metrics**: http://localhost:9090/metrics
3. **Test Queries**: Use Prometheus query interface

### Test Grafana Integration

1. **Verify Data Source**: Check Prometheus connection
2. **Import Dashboard**: Test with sample dashboard
3. **Check Alerts**: Verify alert rule evaluation

## 🔍 Monitoring Your Services

### Adding Metrics to Your Code

```python
from src.utils.prometheus_metrics import get_metrics_collector

# Get metrics collector
metrics = get_metrics_collector("MyService")

# Record API calls
metrics.record_api_call("/api/data", "GET", 200, 0.125, 1024)

# Record service operations
metrics.record_service_call("data_processing", True, 0.045)

# Record trade signals
metrics.record_trade_signal("BUY", "QQQ", 0.85)

# Set business metrics
metrics.set_strategy_performance("crossover", "win_rate", "1h", 0.72)
```

### Starting Metrics Server

```python
from src.utils.metrics_server import start_metrics_server

# Start metrics server for your service
server = start_metrics_server(
    host="localhost",
    port=8000,
    service_name="MyService"
)

# Your service code here...

# Server runs in background, expose /metrics endpoint
```

## 🚨 Troubleshooting

### Common Issues

#### "No Data" in Grafana
- **Check Prometheus targets**: http://localhost:9090/targets
- **Verify metrics endpoint**: `curl http://localhost:8000/metrics`
- **Check firewall**: Ensure ports are accessible

#### Prometheus Connection Issues
- **Verify Docker containers**: `docker-compose ps`
- **Check logs**: `docker-compose logs prometheus`
- **Restart services**: `docker-compose restart`

#### Metrics Not Updating
- **Check scrape interval**: Verify Prometheus config
- **Verify endpoint health**: Check `/health` endpoints
- **Check service logs**: Look for errors in metrics collection

### Debug Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs prometheus
docker-compose logs grafana
docker-compose logs alertmanager

# Restart services
docker-compose restart

# Check metrics endpoints
curl -v http://localhost:8000/metrics
curl -v http://localhost:8000/health
```

## 📚 Next Steps

### 1. Customize Dashboards
- Modify existing dashboards for your needs
- Add new panels for specific metrics
- Configure alert thresholds

### 2. Set Up Notifications
- Configure email/Slack notifications in Alertmanager
- Set up webhook receivers
- Test alert delivery

### 3. Scale Monitoring
- Add more services to Prometheus targets
- Create service-specific dashboards
- Implement custom metrics for business logic

### 4. Performance Tuning
- Optimize scrape intervals
- Configure metric retention policies
- Monitor Prometheus resource usage

## 🔗 Useful Links

- **Prometheus**: https://prometheus.io/docs/
- **Grafana**: https://grafana.com/docs/
- **Alertmanager**: https://prometheus.io/docs/alerting/latest/alertmanager/
- **Prometheus Client**: https://github.com/prometheus/client_python

---

*This guide covers the Prometheus-based monitoring setup for Kite-Trade. For questions or issues, check the troubleshooting section or refer to the main observability documentation.*
