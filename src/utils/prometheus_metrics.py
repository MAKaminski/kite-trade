#!/usr/bin/env python3
"""
Prometheus Metrics Collector for Kite-Trade System
Provides comprehensive metrics collection for monitoring and alerting
"""

import time
import psutil
import threading
from typing import Dict, Any, Optional
from prometheus_client import (
    Counter, Histogram, Gauge, Summary, 
    generate_latest, CONTENT_TYPE_LATEST,
    CollectorRegistry, multiprocess
)

class KiteTradeMetrics:
    """Prometheus metrics collector for Kite-Trade system"""
    
    def __init__(self, service_name: str, registry: Optional[CollectorRegistry] = None):
        self.service_name = service_name
        self.registry = registry or CollectorRegistry()
        
        # Initialize metrics
        self._init_api_metrics()
        self._init_service_metrics()
        self._init_trading_metrics()
        self._init_system_metrics()
        self._init_business_metrics()
        
        # Start background collection
        self._start_background_collection()
    
    def _init_api_metrics(self):
        """Initialize API-related metrics"""
        # API call counters
        self.api_calls_total = Counter(
            'api_calls_total',
            'Total number of API calls',
            ['service', 'endpoint', 'method', 'status_code'],
            registry=self.registry
        )
        
        # API response time histograms
        self.api_response_time_seconds = Histogram(
            'api_response_time_seconds',
            'API response time in seconds',
            ['service', 'endpoint', 'method'],
            buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
            registry=self.registry
        )
        
        # API response size
        self.api_response_size_bytes = Histogram(
            'api_response_size_bytes',
            'API response size in bytes',
            ['service', 'endpoint'],
            buckets=[1024, 10240, 102400, 1048576],  # 1KB, 10KB, 100KB, 1MB
            registry=self.registry
        )
        
        # API rate limiting
        self.api_rate_limit_remaining = Gauge(
            'api_rate_limit_remaining',
            'Remaining API calls in current window',
            ['service', 'endpoint', 'rate_limit_window'],
            registry=self.registry
        )
        
        # API errors
        self.api_errors_total = Counter(
            'api_errors_total',
            'Total number of API errors',
            ['service', 'endpoint', 'error_type', 'status_code'],
            registry=self.registry
        )
    
    def _init_service_metrics(self):
        """Initialize service-related metrics"""
        # Service execution counters
        self.service_calls_total = Counter(
            'service_calls_total',
            'Total number of service calls',
            ['service', 'operation', 'success'],
            registry=self.registry
        )
        
        # Service execution time
        self.service_execution_time_seconds = Histogram(
            'service_execution_time_seconds',
            'Service execution time in seconds',
            ['service', 'operation'],
            buckets=[0.01, 0.1, 0.5, 1.0, 5.0],
            registry=self.registry
        )
        
        # Service health status
        self.service_health_status = Gauge(
            'service_health_status',
            'Service health status (1=healthy, 0=unhealthy)',
            ['service'],
            registry=self.registry
        )
        
        # Service uptime
        self.service_uptime_seconds = Gauge(
            'service_uptime_seconds',
            'Service uptime in seconds',
            ['service'],
            registry=self.registry
        )
    
    def _init_trading_metrics(self):
        """Initialize trading-related metrics"""
        # Trade signals
        self.trade_signals_total = Counter(
            'trade_signals_total',
            'Total number of trade signals generated',
            ['signal_type', 'ticker', 'confidence_level'],
            registry=self.registry
        )
        
        # Signal accuracy
        self.signal_accuracy = Gauge(
            'signal_accuracy',
            'Accuracy of trade signals (0-1)',
            ['signal_type', 'ticker', 'timeframe'],
            registry=self.registry
        )
        
        # Execution latency
        self.trade_execution_latency_seconds = Histogram(
            'trade_execution_latency_seconds',
            'Time from signal generation to execution',
            ['signal_type', 'ticker'],
            buckets=[0.1, 0.5, 1.0, 5.0],
            registry=self.registry
        )
        
        # Market data freshness
        self.data_freshness_seconds = Gauge(
            'data_freshness_seconds',
            'Time difference between current time and latest data timestamp',
            ['ticker', 'timeframe'],
            registry=self.registry
        )
        
        # Data quality score
        self.data_quality_score = Gauge(
            'data_quality_score',
            'Data quality score (0-100)',
            ['ticker', 'timeframe'],
            registry=self.registry
        )
    
    def _init_system_metrics(self):
        """Initialize system resource metrics"""
        # Memory usage
        self.memory_usage_bytes = Gauge(
            'memory_usage_bytes',
            'Current memory consumption in bytes',
            ['service', 'type'],
            registry=self.registry
        )
        
        # CPU usage
        self.cpu_usage_percent = Gauge(
            'cpu_usage_percent',
            'CPU utilization percentage',
            ['service'],
            registry=self.registry
        )
        
        # Disk usage
        self.disk_usage_bytes = Gauge(
            'disk_usage_bytes',
            'Disk usage in bytes',
            ['path', 'type'],
            registry=self.registry
        )
        
        # Database connections
        self.database_connections = Gauge(
            'database_connections',
            'Number of database connections',
            ['status'],
            registry=self.registry
        )
        
        # Database query duration
        self.database_query_duration_seconds = Histogram(
            'database_query_duration_seconds',
            'Database query execution time',
            ['query_type', 'table'],
            buckets=[0.01, 0.1, 0.5, 1.0],
            registry=self.registry
        )
    
    def _init_business_metrics(self):
        """Initialize business-related metrics"""
        # Strategy performance
        self.strategy_performance = Gauge(
            'strategy_performance',
            'Trading strategy performance metrics',
            ['strategy_name', 'metric_type', 'timeframe'],
            registry=self.registry
        )
        
        # Risk metrics
        self.risk_metrics = Gauge(
            'risk_metrics',
            'Risk management metrics',
            ['risk_type', 'ticker'],
            registry=self.registry
        )
        
        # Market volatility
        self.market_volatility = Gauge(
            'market_volatility',
            'Market volatility measures',
            ['ticker', 'timeframe', 'volatility_type'],
            registry=self.registry
        )
        
        # Trend strength
        self.trend_strength = Gauge(
            'trend_strength',
            'Technical indicator strength scores',
            ['indicator', 'ticker', 'timeframe'],
            registry=self.registry
        )
    
    def _start_background_collection(self):
        """Start background collection of system metrics"""
        def collect_system_metrics():
            while True:
                try:
                    # Collect system metrics
                    self._collect_memory_metrics()
                    self._collect_cpu_metrics()
                    self._collect_disk_metrics()
                    
                    # Update service uptime
                    self.service_uptime_seconds.labels(service=self.service_name).set(
                        time.time() - self._start_time
                    )
                    
                    # Sleep for collection interval
                    time.sleep(15)  # Collect every 15 seconds
                    
                except Exception as e:
                    print(f"Error collecting system metrics: {e}")
                    time.sleep(60)  # Wait longer on error
        
        self._start_time = time.time()
        self._collector_thread = threading.Thread(
            target=collect_system_metrics, 
            daemon=True
        )
        self._collector_thread.start()
    
    def _collect_memory_metrics(self):
        """Collect memory usage metrics"""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            
            self.memory_usage_bytes.labels(
                service=self.service_name, 
                type='rss'
            ).set(memory_info.rss)
            
            self.memory_usage_bytes.labels(
                service=self.service_name, 
                type='vms'
            ).set(memory_info.vms)
            
        except Exception as e:
            print(f"Error collecting memory metrics: {e}")
    
    def _collect_cpu_metrics(self):
        """Collect CPU usage metrics"""
        try:
            process = psutil.Process()
            cpu_percent = process.cpu_percent()
            
            self.cpu_usage_percent.labels(
                service=self.service_name
            ).set(cpu_percent)
            
        except Exception as e:
            print(f"Error collecting CPU metrics: {e}")
    
    def _collect_disk_metrics(self):
        """Collect disk usage metrics"""
        try:
            # Check current working directory
            cwd = psutil.disk_usage('.')
            self.disk_usage_bytes.labels(
                path='.', 
                type='total'
            ).set(cwd.total)
            
            self.disk_usage_bytes.labels(
                path='.', 
                type='used'
            ).set(cwd.used)
            
            self.disk_usage_bytes.labels(
                path='.', 
                type='free'
            ).set(cwd.free)
            
        except Exception as e:
            print(f"Error collecting disk metrics: {e}")
    
    # API metrics methods
    def record_api_call(self, endpoint: str, method: str, status_code: int, 
                       response_time: float, response_size: Optional[int] = None):
        """Record an API call"""
        self.api_calls_total.labels(
            service=self.service_name,
            endpoint=endpoint,
            method=method,
            status_code=status_code
        ).inc()
        
        self.api_response_time_seconds.labels(
            service=self.service_name,
            endpoint=endpoint,
            method=method
        ).observe(response_time)
        
        if response_size:
            self.api_response_size_bytes.labels(
                service=self.service_name,
                endpoint=endpoint
            ).observe(response_size)
        
        # Record errors
        if status_code >= 400:
            error_type = 'client_error' if status_code < 500 else 'server_error'
            self.api_errors_total.labels(
                service=self.service_name,
                endpoint=endpoint,
                error_type=error_type,
                status_code=status_code
            ).inc()
    
    def record_api_rate_limit(self, endpoint: str, remaining: int, window: str):
        """Record API rate limit information"""
        self.api_rate_limit_remaining.labels(
            service=self.service_name,
            endpoint=endpoint,
            rate_limit_window=window
        ).set(remaining)
    
    # Service metrics methods
    def record_service_call(self, operation: str, success: bool, duration: float):
        """Record a service call"""
        self.service_calls_total.labels(
            service=self.service_name,
            operation=operation,
            success=str(success).lower()
        ).inc()
        
        self.service_execution_time_seconds.labels(
            service=self.service_name,
            operation=operation
        ).observe(duration)
    
    def set_service_health(self, healthy: bool):
        """Set service health status"""
        self.service_health_status.labels(
            service=self.service_name
        ).set(1 if healthy else 0)
    
    # Trading metrics methods
    def record_trade_signal(self, signal_type: str, ticker: str, confidence: float):
        """Record a trade signal"""
        confidence_level = self._get_confidence_level(confidence)
        
        self.trade_signals_total.labels(
            signal_type=signal_type,
            ticker=ticker,
            confidence_level=confidence_level
        ).inc()
    
    def set_signal_accuracy(self, signal_type: str, ticker: str, 
                           timeframe: str, accuracy: float):
        """Set signal accuracy"""
        self.signal_accuracy.labels(
            signal_type=signal_type,
            ticker=ticker,
            timeframe=timeframe
        ).set(accuracy)
    
    def record_execution_latency(self, signal_type: str, ticker: str, latency: float):
        """Record trade execution latency"""
        self.trade_execution_latency_seconds.labels(
            signal_type=signal_type,
            ticker=ticker
        ).observe(latency)
    
    def set_data_freshness(self, ticker: str, timeframe: str, freshness: float):
        """Set data freshness"""
        self.data_freshness_seconds.labels(
            ticker=ticker,
            timeframe=timeframe
        ).set(freshness)
    
    def set_data_quality(self, ticker: str, timeframe: str, quality: float):
        """Set data quality score"""
        self.data_quality_score.labels(
            ticker=ticker,
            timeframe=timeframe
        ).set(quality)
    
    # Database metrics methods
    def record_database_query(self, query_type: str, table: str, duration: float):
        """Record database query duration"""
        self.database_query_duration_seconds.labels(
            query_type=query_type,
            table=table
        ).observe(duration)
    
    def set_database_connections(self, active: int, idle: int, total: int):
        """Set database connection counts"""
        self.database_connections.labels(status='active').set(active)
        self.database_connections.labels(status='idle').set(idle)
        self.database_connections.labels(status='total').set(total)
    
    # Business metrics methods
    def set_strategy_performance(self, strategy_name: str, metric_type: str, 
                                timeframe: str, value: float):
        """Set strategy performance metric"""
        self.strategy_performance.labels(
            strategy_name=strategy_name,
            metric_type=metric_type,
            timeframe=timeframe
        ).set(value)
    
    def set_risk_metric(self, risk_type: str, ticker: str, value: float):
        """Set risk metric"""
        self.risk_metrics.labels(
            risk_type=risk_type,
            ticker=ticker
        ).set(value)
    
    def set_market_volatility(self, ticker: str, timeframe: str, 
                             volatility_type: str, value: float):
        """Set market volatility metric"""
        self.market_volatility.labels(
            ticker=ticker,
            timeframe=timeframe,
            volatility_type=volatility_type
        ).set(value)
    
    def set_trend_strength(self, indicator: str, ticker: str, 
                          timeframe: str, value: float):
        """Set trend strength metric"""
        self.trend_strength.labels(
            indicator=indicator,
            ticker=ticker,
            timeframe=timeframe
        ).set(value)
    
    def _get_confidence_level(self, confidence: float) -> str:
        """Convert confidence score to level string"""
        if confidence >= 0.8:
            return 'high'
        elif confidence >= 0.6:
            return 'medium'
        elif confidence >= 0.4:
            return 'low'
        else:
            return 'very_low'
    
    def generate_metrics(self) -> str:
        """Generate metrics in Prometheus format"""
        return generate_latest(self.registry).decode('utf-8')
    
    def get_registry(self) -> CollectorRegistry:
        """Get the metrics registry"""
        return self.registry

# Convenience function to create metrics collector
def get_metrics_collector(service_name: str) -> KiteTradeMetrics:
    """Get a Prometheus metrics collector for a service"""
    return KiteTradeMetrics(service_name)

# Example usage
if __name__ == "__main__":
    # Test the metrics collector
    metrics = get_metrics_collector("TestService")
    
    # Record some test metrics
    metrics.record_api_call("/api/test", "GET", 200, 0.125, 1024)
    metrics.record_service_call("data_processing", True, 0.045)
    metrics.record_trade_signal("BUY", "QQQ", 0.85)
    metrics.set_service_health(True)
    
    # Generate and display metrics
    print("📊 Generated Prometheus Metrics:")
    print("=" * 50)
    print(metrics.generate_metrics())
    
    print("\n✅ Metrics collector test completed!")
