#!/usr/bin/env python3
"""
Centralized Constants for QQQ Trading System
All configuration values should be defined here
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_env_var(key: str, default: Optional[str] = None, required: bool = False) -> str:
    """Get environment variable with proper error handling"""
    value = os.getenv(key, default)
    if required and not value:
        raise ValueError(f"Required environment variable {key} is not set")
    return value

################################################################################################
# API CONFIGURATION
################################################################################################
# Load API key from environment variable - NEVER hardcode this!
POLYGON_API_KEY = get_env_var('POLYGON_API_KEY', required=True)
TICKER = get_env_var('TICKER', 'QQQ')
TIMESPAN = get_env_var('TIMESPAN', 'minute')
MULTIPLIER = int(get_env_var('MULTIPLIER', '1'))
SMA_WINDOW = int(get_env_var('SMA_WINDOW', '9'))
SERIES_TYPE = get_env_var('SERIES_TYPE', 'close')

################################################################################################
# DATABASE CONFIGURATION
################################################################################################
DATABASE_PATH = get_env_var('DATABASE_PATH', 'data.db')
BACKUP_DATABASE_PATH = get_env_var('BACKUP_DATABASE_PATH', 'data_backup.db')

################################################################################################
# EXECUTION MODES
################################################################################################
# Service execution patterns
EXECUTION_CONTINUOUS = "continuous"      # Real-time, no delays
EXECUTION_INTERVAL = "interval"          # Time-based execution
EXECUTION_ADHOC = "ad-hoc"              # On-demand execution

# Default execution mode
DEFAULT_EXECUTION_MODE = get_env_var('DEFAULT_EXECUTION_MODE', EXECUTION_CONTINUOUS)

################################################################################################
# TIMING CONFIGURATION
################################################################################################
# Intervals in seconds
CONTINUOUS_INTERVAL = float(get_env_var('CONTINUOUS_INTERVAL', '0.1'))  # Minimal delay for continuous mode
STANDARD_INTERVAL = int(get_env_var('STANDARD_INTERVAL', '60'))         # Standard 1-minute intervals
CUSTOM_INTERVAL_MIN = int(get_env_var('CUSTOM_INTERVAL_MIN', '1'))     # Minimum custom interval
CUSTOM_INTERVAL_MAX = int(get_env_var('CUSTOM_INTERVAL_MAX', '3600'))  # Maximum custom interval (1 hour)

# API rate limiting
API_RATE_LIMIT_DELAY = float(get_env_var('API_RATE_LIMIT_DELAY', '0.1'))  # Delay between API calls
API_MAX_RETRIES = int(get_env_var('API_MAX_RETRIES', '3'))                 # Maximum API retry attempts

################################################################################################
# DATA PROCESSING
################################################################################################
# Batch sizes
BATCH_SIZE_SMALL = int(get_env_var('BATCH_SIZE_SMALL', '100'))
BATCH_SIZE_MEDIUM = int(get_env_var('BATCH_SIZE_MEDIUM', '1000'))
BATCH_SIZE_LARGE = int(get_env_var('BATCH_SIZE_LARGE', '10000'))

# Data limits
MAX_RECORDS_PER_QUERY = int(get_env_var('MAX_RECORDS_PER_QUERY', '50000'))
MAX_HISTORICAL_DAYS = int(get_env_var('MAX_HISTORICAL_DAYS', '30'))

################################################################################################
# LOGGING CONFIGURATION
################################################################################################
# Log levels
LOG_LEVEL_MINIMAL = "minimal"           # Default: essential info only
LOG_LEVEL_STANDARD = "standard"         # Standard logging
LOG_LEVEL_VERBOSE = "verbose"           # Detailed logging for debugging

# Default log level
DEFAULT_LOG_LEVEL = get_env_var('DEFAULT_LOG_LEVEL', LOG_LEVEL_MINIMAL)

# Log formats
LOG_FORMAT_MINIMAL = "✓ {message}"      # Success messages
LOG_FORMAT_ERROR = "✗ {message}"        # Error messages
LOG_FORMAT_INFO = "ℹ {message}"         # Info messages

################################################################################################
# TRADING CONFIGURATION
################################################################################################
# Position management
STOP_LOSS_PERCENTAGE = int(get_env_var('STOP_LOSS_PERCENTAGE', '200'))  # 200% stop loss
TAKE_PROFIT_PERCENTAGE = int(get_env_var('TAKE_PROFIT_PERCENTAGE', '50'))  # 50% take profit

# Signal types
SIGNAL_TYPE_LONG = "LONG"
SIGNAL_TYPE_SHORT = "SHORT"
SIGNAL_TYPE_CLOSE = "CLOSE"

# Action types
ACTION_BUY_TO_OPEN = "BUY TO OPEN"
ACTION_SELL_TO_OPEN = "SELL TO OPEN"
ACTION_BUY_TO_CLOSE = "BUY TO CLOSE"
ACTION_SELL_TO_CLOSE = "SELL TO CLOSE"

################################################################################################
# ERROR HANDLING
################################################################################################
# Retry configuration
MAX_RETRY_ATTEMPTS = int(get_env_var('MAX_RETRY_ATTEMPTS', '3'))
RETRY_DELAY_SECONDS = int(get_env_var('RETRY_DELAY_SECONDS', '5'))
FATAL_ERROR_RESTART_DELAY = int(get_env_var('FATAL_ERROR_RESTART_DELAY', '10'))

# Error thresholds
MAX_CONSECUTIVE_ERRORS = int(get_env_var('MAX_CONSECUTIVE_ERRORS', '5'))
ERROR_RESET_THRESHOLD = int(get_env_var('ERROR_RESET_THRESHOLD', '10'))  # Reset error count after successful operations

################################################################################################
# PERFORMANCE CONFIGURATION
################################################################################################
# Memory management
MAX_MEMORY_USAGE_MB = int(get_env_var('MAX_MEMORY_USAGE_MB', '512'))
GARBAGE_COLLECTION_INTERVAL = int(get_env_var('GARBAGE_COLLECTION_INTERVAL', '100'))  # Operations between GC calls

# Database optimization
DATABASE_CLEANUP_INTERVAL = int(get_env_var('DATABASE_CLEANUP_INTERVAL', '1000'))  # Records before cleanup
MAX_DATABASE_SIZE_MB = int(get_env_var('MAX_DATABASE_SIZE_MB', '100'))  # Maximum database size

################################################################################################
# DEVELOPMENT CONFIGURATION
################################################################################################
# Debug settings
DEBUG_MODE = get_env_var('DEBUG_MODE', 'false').lower() == 'true'
DEBUG_LOG_LEVEL = get_env_var('DEBUG_LOG_LEVEL', LOG_LEVEL_VERBOSE)
DEBUG_SKIP_API_CALLS = get_env_var('DEBUG_SKIP_API_CALLS', 'false').lower() == 'true'  # Skip actual API calls during development

# Testing configuration
TEST_MODE = get_env_var('TEST_MODE', 'false').lower() == 'true'
TEST_DATABASE_PATH = get_env_var('TEST_DATABASE_PATH', 'test_data.db')
MOCK_API_RESPONSES = get_env_var('MOCK_API_RESPONSES', 'false').lower() == 'true'
