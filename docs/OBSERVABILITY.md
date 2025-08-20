# OBSERVABILITY.md

# Kite-Trade System Observability Framework

This document outlines the comprehensive observability strategy for the Kite-Trade system, including all metrics, logs, and monitoring capabilities.

## 🎯 Overview

The Kite-Trade system implements a multi-layered observability framework that provides real-time visibility into:
- **System Performance**: Response times, throughput, and resource utilization
- **Trading Operations**: Signal generation, execution, and performance
- **API Health**: Polygon.io API performance and rate limiting
- **Business Metrics**: Trade signals, success rates, and profitability
- **Infrastructure**: Service health, database performance, and system resources

## 📊 Metrics Categories

### 1. System Performance Metrics

#### Response Time Metrics
- **API Response Time**: `api_response_time_seconds`
  - Histogram with buckets: 0.1s, 0.5s, 1s, 2s, 5s, 10s+
  - Labels: `service`, `endpoint`, `method`
  - Alert threshold: >2s response time

- **Service Execution Time**: `service_execution_time_seconds`
  - Histogram with buckets: 0.01s, 0.1s, 0.5s, 1s, 5s+
  - Labels: `service`, `operation`
  - Alert threshold: >1s execution time

#### Throughput Metrics
- **API Call Rate**: `api_calls_total`
  - Counter with labels: `service`, `endpoint`, `method`, `status_code`
  - Rate calculation: `rate(api_calls_total[5m])`

- **Service Call Rate**: `service_calls_total`
  - Counter with labels: `service`, `operation`, `success`
  - Rate calculation: `rate(service_calls_total[5m])`

#### Success Rate Metrics
- **API Success Rate**: `api_success_rate`
  - Ratio: `rate(api_calls_total{status_code!~"5.."}[5m]) / rate(api_calls_total[5m])`
  - Alert threshold: <95% success rate

- **Service Success Rate**: `service_success_rate`
  - Ratio: `rate(service_calls_total{success="true"}[5m]) / rate(service_calls_total[5m])`
  - Alert threshold: <90% success rate

### 2. Trading System Metrics

#### Trade Signal Metrics
- **Signal Generation Rate**: `trade_signals_total`
  - Counter with labels: `signal_type`, `ticker`, `confidence_level`
  - Rate calculation: `rate(trade_signals_total[5m])`

- **Signal Types Distribution**: `trade_signal_types`
  - Counter with labels: `signal_type` (BUY, SELL, HOLD)
  - Histogram: `increase(trade_signals_total[5m])`

#### Trading Performance Metrics
- **Signal Accuracy**: `signal_accuracy`
  - Ratio of profitable signals to total signals
  - Labels: `signal_type`, `timeframe`

- **Execution Latency**: `trade_execution_latency_seconds`
  - Time from signal generation to execution
  - Histogram with buckets: 0.1s, 0.5s, 1s, 5s+

#### Market Data Metrics
- **Data Freshness**: `data_freshness_seconds`
  - Time difference between current time and latest data timestamp
  - Alert threshold: >60s stale data

- **Data Quality**: `data_quality_score`
  - Score based on completeness and validity of market data
  - Range: 0-100, Alert threshold: <80

### 3. API Health Metrics

#### Polygon.io API Metrics
- **API Rate Limiting**: `api_rate_limit_remaining`
  - Remaining API calls in current window
  - Labels: `endpoint`, `rate_limit_window`
  - Alert threshold: <100 remaining calls

- **API Error Distribution**: `api_errors_total`
  - Counter with labels: `endpoint`, `error_type`, `status_code`
  - Error types: `rate_limit`, `authentication`, `server_error`, `network_error`

- **API Response Size**: `api_response_size_bytes`
  - Size of API responses
  - Histogram with buckets: 1KB, 10KB, 100KB, 1MB+

#### API Performance Metrics
- **Endpoint Performance**: `endpoint_performance`
  - Response time and success rate per endpoint
  - Labels: `endpoint`, `method`
  - SLO: 99th percentile <500ms

### 4. Infrastructure Metrics

#### System Resource Metrics
- **Memory Usage**: `memory_usage_bytes`
  - Current memory consumption
  - Labels: `service`, `type` (heap, stack, total)
  - Alert threshold: >80% of available memory

- **CPU Usage**: `cpu_usage_percent`
  - CPU utilization per service
  - Labels: `service`
  - Alert threshold: >90% CPU usage

- **Disk Usage**: `disk_usage_bytes`
  - Database and log file sizes
  - Labels: `path`, `type`
  - Alert threshold: >90% disk usage

#### Database Metrics
- **Database Performance**: `database_query_duration_seconds`
  - Query execution time
  - Histogram with buckets: 0.01s, 0.1s, 0.5s, 1s+
  - Labels: `query_type`, `table`

- **Database Size**: `database_size_bytes`
  - Current database file size
  - Labels: `database_name`
  - Alert threshold: >100MB

- **Connection Pool**: `database_connections`
  - Active database connections
  - Labels: `status` (active, idle, total)
  - Alert threshold: >80% connection pool usage

### 5. Business Metrics

#### Trading Strategy Metrics
- **Strategy Performance**: `strategy_performance`
  - Win rate, profit factor, Sharpe ratio
  - Labels: `strategy_name`, `timeframe`

- **Risk Metrics**: `risk_metrics`
  - Maximum drawdown, VaR, position sizing
  - Labels: `risk_type`

#### Market Analysis Metrics
- **Market Volatility**: `market_volatility`
  - Realized and implied volatility measures
  - Labels: `ticker`, `timeframe`

- **Trend Strength**: `trend_strength`
  - Technical indicator strength scores
  - Labels: `indicator`, `ticker`

## 📝 Log Categories

### 1. Application Logs

#### Service Lifecycle Logs
```python
# Service startup/shutdown
logger.info("🚀 Service started", extra_data={
    "service": "PolygonDownloader",
    "version": "1.0.0",
    "environment": "production"
})

logger.info("🛑 Service stopped", extra_data={
    "service": "PolygonDownloader",
    "uptime_seconds": 3600,
    "reason": "graceful_shutdown"
})
```

#### Business Logic Logs
```python
# Trade signal generation
logger.info("📊 Trade signal generated", extra_data={
    "signal_type": "BUY",
    "ticker": "QQQ",
    "price": 150.25,
    "confidence": 0.85,
    "indicators": ["SMA_crossover", "VWAP_support"],
    "timestamp": "2024-01-15T10:30:00Z"
})

# Data processing
logger.info("🔄 Data processed", extra_data={
    "records_processed": 1000,
    "processing_time_ms": 125,
    "data_quality_score": 95
})
```

### 2. Performance Logs

#### API Call Logs
```python
# API performance tracking
logger.api_call("/v2/aggs/ticker/QQQ/range/1/minute/2024-01-15/2024-01-15", 
                "GET", 200, 0.125, extra_data={
    "data_points": 390,
    "response_size_kb": 45
})
```

#### Service Performance Logs
```python
# Service execution tracking
logger.performance("data_normalization", 0.045, extra_data={
    "input_records": 1000,
    "output_records": 1000,
    "transformations_applied": ["timestamp_convert", "price_adjust"]
})
```

### 3. Error and Warning Logs

#### Error Logs
```python
# API errors
logger.error("❌ API request failed", extra_data={
    "endpoint": "/v2/aggs/ticker/QQQ/range/1/minute/2024-01-15/2024-01-15",
    "status_code": 429,
    "error_message": "Rate limit exceeded",
    "retry_attempt": 1,
    "rate_limit_reset": "2024-01-15T10:31:00Z"
})

# Service errors
logger.error("❌ Service execution failed", extra_data={
    "service": "CrossOverDetector",
    "operation": "detect_crossover",
    "error_type": "ValueError",
    "error_message": "Insufficient data for SMA calculation",
    "data_points_available": 5,
    "data_points_required": 9
})
```

#### Warning Logs
```python
# Performance warnings
logger.warning("⚠️ Slow operation detected", extra_data={
    "operation": "database_query",
    "duration_seconds": 2.5,
    "threshold_seconds": 1.0,
    "query": "SELECT * FROM market_data WHERE timestamp > ?"
})

# Data quality warnings
logger.warning("⚠️ Data quality issue", extra_data={
    "issue_type": "missing_data",
    "ticker": "QQQ",
    "timeframe": "1 minute",
    "missing_periods": 5,
    "total_periods": 390
})
```

### 4. Security and Audit Logs

#### Authentication Logs
```python
# API key usage
logger.info("🔑 API key used", extra_data={
    "api_provider": "Polygon.io",
    "endpoint": "/v2/aggs/ticker/QQQ/range/1/minute/2024-01-15/2024-01-15",
    "rate_limit_remaining": 450,
    "user_agent": "KiteTrade/1.0.0"
})
```

#### Access Control Logs
```python
# Service access
logger.info("🔐 Service accessed", extra_data={
    "service": "TradeSignalGenerator",
    "user": "system",
    "permission_level": "admin",
    "action": "generate_signals",
    "ip_address": "127.0.0.1"
})
```

## 🚨 Alerting Strategy

### Critical Alerts (P0)
- **System Down**: Any core service unavailable
- **Data Pipeline Failure**: No new data for >5 minutes
- **API Rate Limit Exceeded**: No remaining API calls
- **Database Connection Failure**: Cannot connect to database

### High Priority Alerts (P1)
- **High Error Rate**: >10% error rate in any service
- **Slow Response Time**: >5s response time for critical operations
- **Memory Pressure**: >90% memory usage
- **Data Quality Issues**: <80% data quality score

### Medium Priority Alerts (P2)
- **Performance Degradation**: >2s response time for normal operations
- **High CPU Usage**: >80% CPU usage
- **Disk Space Low**: >85% disk usage
- **Service Restarts**: >3 restarts in 1 hour

### Low Priority Alerts (P3)
- **Warning Thresholds**: Approaching critical thresholds
- **Info Notifications**: System status updates
- **Performance Trends**: Gradual performance degradation

## 📈 Dashboard Configuration

### Main Trading Dashboard
- **System Health Overview**: Service status and uptime
- **API Performance**: Response times and success rates
- **Trade Signals**: Signal generation and accuracy
- **Error Rates**: Error distribution and trends
- **Service Status Table**: Real-time service health

### API Monitoring Dashboard
- **API Call Volume**: Request rate per endpoint
- **Response Time Distribution**: Performance heatmap
- **Error Rate by Endpoint**: Error analysis
- **Rate Limiting Status**: Remaining API calls

### Performance Dashboard
- **Service Performance**: Execution time trends
- **Resource Utilization**: CPU, memory, disk usage
- **Database Performance**: Query performance metrics
- **System Throughput**: Operations per second

### Business Intelligence Dashboard
- **Trading Performance**: Strategy metrics and P&L
- **Market Analysis**: Volatility and trend indicators
- **Signal Quality**: Accuracy and confidence scores
- **Risk Metrics**: Drawdown and position sizing

## 🔧 Implementation Details

### Metrics Collection
- **Prometheus Integration**: Native Prometheus metrics
- **Custom Metrics**: Application-specific business metrics
- **Histogram Buckets**: Optimized for trading system requirements
- **Label Cardinality**: Controlled to prevent metric explosion

### Metrics Collection
- **Prometheus Integration**: Native Prometheus metrics collection
- **Custom Metrics**: Application-specific business metrics
- **Histogram Buckets**: Optimized for trading system requirements
- **Label Cardinality**: Controlled to prevent metric explosion

### Monitoring Stack
- **Grafana**: Dashboard visualization and alerting
- **Prometheus**: Metrics collection and storage
- **Alertmanager**: Alert routing and notification
- **Local Metrics Server**: HTTP endpoints for Prometheus scraping

### Data Retention
- **Metrics**: 15 days high resolution, 1 year low resolution
- **Local Logs**: 30 days for production systems
- **Backup**: Daily backups with 7-day retention

## 📚 Best Practices

### Metric Naming
- Use descriptive names: `api_response_time_seconds` not `response_time`
- Include units in metric names: `memory_usage_bytes`, `cpu_usage_percent`
- Use consistent prefixes: `kite_trade_*` for custom metrics

### Label Usage
- Keep label cardinality low (<100 values per label)
- Use labels for filtering and grouping
- Avoid high-cardinality values like timestamps or user IDs

### Alert Design
- Set realistic thresholds based on historical data
- Use rate-based alerts for counter metrics
- Implement alert grouping to prevent alert storms
- Test alerts in staging environments

### Performance Impact
- Sample high-volume metrics appropriately
- Use async logging for non-critical operations
- Implement metric caching for expensive calculations
- Monitor observability system performance

## 🚀 Getting Started

### 1. Environment Setup
```bash
# Set Grafana Cloud credentials
export GRAFANA_URL=https://your-instance.grafana.net
export GRAFANA_API_KEY=your_api_key_here
export ENVIRONMENT=production
export HOSTNAME=kite-trade-system
```

### 2. Install Dependencies
```bash
pip install grafana-api requests python-dotenv
```

### 3. Test Configuration
```bash
python3 src/config/grafana_config.py
python3 src/utils/grafana_logger.py
```

### 4. Export Dashboards
```bash
python3 src/config/grafana_dashboards.py
```

### 5. Start Monitoring
```bash
python3 src/main.py
```

## 📞 Support and Maintenance

### Monitoring Maintenance
- **Weekly**: Review alert thresholds and performance baselines
- **Monthly**: Analyze trends and optimize dashboards
- **Quarterly**: Review and update observability strategy

### Troubleshooting
- **Log Analysis**: Use local log files for debugging
- **Metric Investigation**: Use Prometheus queries for performance analysis
- **Dashboard Debugging**: Verify data sources and query syntax

### Documentation Updates
- Update this document when adding new metrics or logs
- Document any changes to alert thresholds or dashboard configurations
- Maintain runbooks for common operational procedures

## 📊 Grafana Dashboard Import

**Automated Import Process**: All 6 Grafana dashboards can now be imported automatically!

### 🚀 **One-Command Import**
```bash
# Import all dashboards automatically
./scripts/import_dashboards.sh

# Or run the Python script directly
python3 scripts/import_all_dashboards.py
```

### 📋 **Available Dashboards**
1. **Professional Dashboard** - Comprehensive system overview
2. **Trading System Dashboard** - Real-time QQQ trading monitoring  
3. **Trading Signals Dashboard** - Signal analysis and performance
4. **API Monitoring Dashboard** - Polygon.io API performance
5. **Basic Logs Dashboard** - Simple log monitoring
6. **Simple Logs Dashboard** - Log debugging and analysis

### ⚙️ **Prerequisites**
Set these environment variables:
```bash
export GRAFANA_URL=https://your-instance.grafana.net
export GRAFANA_API_KEY=your_api_key_here
```

### 🔄 **Features**
- **Automatic Import**: Imports all 6 dashboards in priority order
- **Smart Updates**: Updates existing dashboards instead of creating duplicates
- **Error Handling**: Comprehensive error reporting and retry logic
- **Progress Tracking**: Real-time import status and results

---

*This document is maintained by the Kite-Trade development team and should be updated whenever new observability features are added to the system.*
