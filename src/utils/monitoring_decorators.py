#!/usr/bin/env python3
"""
Monitoring Decorators - Automatically track service performance and calls
"""

import time
import functools
import threading
from typing import Optional, Callable, Any

class MonitoringDecorator:
    """Thread-safe monitoring decorator for tracking service calls"""
    
    def __init__(self, service_name: str, monitor_instance=None):
        self.service_name = service_name
        self.monitor = monitor_instance
        self._lock = threading.Lock()
    
    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            if not self.monitor:
                return func(*args, **kwargs)
            
            start_time = time.time()
            success = False
            error_msg = None
            
            try:
                result = func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                error_msg = str(e)
                raise
            finally:
                response_time = time.time() - start_time
                
                with self._lock:
                    self.monitor.record_service_call(
                        self.service_name,
                        success,
                        response_time,
                        error_msg
                    )
        
        return wrapper

def monitor_service(service_name: str, monitor_instance=None):
    """Decorator to monitor service calls automatically"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            if not monitor_instance:
                return func(*args, **kwargs)
            
            start_time = time.time()
            success = False
            error_msg = None
            
            try:
                result = func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                error_msg = str(e)
                raise
            finally:
                response_time = time.time() - start_time
                monitor_instance.record_service_call(
                    service_name,
                    success,
                    response_time,
                    error_msg
                )
        
        return wrapper
    return decorator

def track_performance(service_name: str):
    """Decorator to track performance metrics"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                execution_time = time.time() - start_time
                # You can add custom performance tracking here
                if execution_time > 1.0:  # Log slow operations
                    print(f"⚠️  {service_name}.{func.__name__} took {execution_time:.3f}s")
        
        return wrapper
    return decorator
