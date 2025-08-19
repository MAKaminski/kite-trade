#!/usr/bin/env python3
"""
Configuration Package for QQQ Trading System
Contains all constants and configuration values
"""

from .constants import *

__all__ = [
    # API Configuration
    'POLYGON_API_KEY',
    'TICKER',
    'TIMESPAN',
    'MULTIPLIER',
    'SMA_WINDOW',
    'SERIES_TYPE',
    
    # Database Configuration
    'DATABASE_PATH',
    'BACKUP_DATABASE_PATH',
    
    # Execution Modes
    'EXECUTION_CONTINUOUS',
    'EXECUTION_INTERVAL',
    'EXECUTION_ADHOC',
    'DEFAULT_EXECUTION_MODE',
    
    # Timing Configuration
    'CONTINUOUS_INTERVAL',
    'STANDARD_INTERVAL',
    'CUSTOM_INTERVAL_MIN',
    'CUSTOM_INTERVAL_MAX',
    'API_RATE_LIMIT_DELAY',
    'API_MAX_RETRIES',
    
    # Data Processing
    'BATCH_SIZE_SMALL',
    'BATCH_SIZE_MEDIUM',
    'BATCH_SIZE_LARGE',
    'MAX_RECORDS_PER_QUERY',
    'MAX_HISTORICAL_DAYS',
    
    # Logging Configuration
    'LOG_LEVEL_MINIMAL',
    'LOG_LEVEL_STANDARD',
    'LOG_LEVEL_VERBOSE',
    'DEFAULT_LOG_LEVEL',
    'LOG_FORMAT_MINIMAL',
    'LOG_FORMAT_ERROR',
    'LOG_FORMAT_INFO',
    
    # Trading Configuration
    'STOP_LOSS_PERCENTAGE',
    'TAKE_PROFIT_PERCENTAGE',
    'SIGNAL_TYPE_LONG',
    'SIGNAL_TYPE_SHORT',
    'SIGNAL_TYPE_CLOSE',
    'ACTION_BUY_TO_OPEN',
    'ACTION_SELL_TO_OPEN',
    'ACTION_BUY_TO_CLOSE',
    'ACTION_SELL_TO_CLOSE',
    
    # Error Handling
    'MAX_RETRY_ATTEMPTS',
    'RETRY_DELAY_SECONDS',
    'FATAL_ERROR_RESTART_DELAY',
    'MAX_CONSECUTIVE_ERRORS',
    'ERROR_RESET_THRESHOLD',
    
    # Performance Configuration
    'MAX_MEMORY_USAGE_MB',
    'GARBAGE_COLLECTION_INTERVAL',
    'DATABASE_CLEANUP_INTERVAL',
    'MAX_DATABASE_SIZE_MB',
    
    # Development Configuration
    'DEBUG_MODE',
    'DEBUG_LOG_LEVEL',
    'DEBUG_SKIP_API_CALLS',
    'TEST_MODE',
    'TEST_DATABASE_PATH',
    'MOCK_API_RESPONSES'
]
