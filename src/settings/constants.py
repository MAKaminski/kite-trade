#!/usr/bin/env python3
"""
Centralized Constants for QQQ Trading System
All configuration values should be defined here
"""

import os
from typing import Optional, Union, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class EnvironmentConfigError(Exception):
    """Custom exception for environment configuration errors"""
    pass

def get_env_var(
    key: str, 
    default: Optional[str] = None, 
    required: bool = False,
    var_type: type = str,
    valid_values: Optional[List[str]] = None,
    min_value: Optional[Union[int, float]] = None,
    max_value: Optional[Union[int, float]] = None
) -> Union[str, int, float, bool]:
    """
    Get environment variable with comprehensive validation
    
    Args:
        key: Environment variable name
        default: Default value if not set
        required: Whether the variable is required
        var_type: Expected type (str, int, float, bool)
        valid_values: List of valid string values
        min_value: Minimum value for numeric types
        max_value: Maximum value for numeric types
    
    Returns:
        Parsed and validated environment variable value
    
    Raises:
        EnvironmentConfigError: If validation fails
    """
    value = os.getenv(key, default)
    
    # Check if required variable is missing
    if required and not value:
        raise EnvironmentConfigError(
            f"Required environment variable '{key}' is not set. "
            f"Please check your .env file in the project root directory. "
            f"You can copy .env.example to .env and fill in the values."
        )
    
    if value is None:
        return None
        
    # Type conversion and validation
    try:
        if var_type == bool:
            converted_value = value.lower() in ('true', '1', 'yes', 'on')
        elif var_type == int:
            converted_value = int(value)
        elif var_type == float:
            converted_value = float(value)
        else:
            converted_value = str(value)
            
    except ValueError as e:
        raise EnvironmentConfigError(
            f"Environment variable '{key}' has invalid value '{value}'. "
            f"Expected type: {var_type.__name__}. Error: {e}"
        )
    
    # Validate against allowed values
    if valid_values and str(converted_value) not in valid_values:
        raise EnvironmentConfigError(
            f"Environment variable '{key}' has invalid value '{converted_value}'. "
            f"Valid values are: {', '.join(valid_values)}"
        )
    
    # Validate numeric ranges
    if var_type in (int, float) and converted_value is not None:
        if min_value is not None and converted_value < min_value:
            raise EnvironmentConfigError(
                f"Environment variable '{key}' value {converted_value} is below minimum {min_value}"
            )
        if max_value is not None and converted_value > max_value:
            raise EnvironmentConfigError(
                f"Environment variable '{key}' value {converted_value} is above maximum {max_value}"
            )
    
    return converted_value

def validate_api_key(api_key: str) -> bool:
    """Validate Polygon API key format"""
    if not api_key:
        return False
    # Basic validation - Polygon API keys are typically alphanumeric
    return len(api_key) >= 10 and api_key.replace('_', '').isalnum()

def validate_environment_config():
    """Validate critical environment configuration on startup"""
    errors = []
    
    # Validate API key format
    try:
        api_key = get_env_var('POLYGON_API_KEY', required=True)
        if not validate_api_key(api_key):
            errors.append(
                "POLYGON_API_KEY appears to be invalid. "
                "Please ensure you have a valid Polygon.io API key."
            )
    except EnvironmentConfigError as e:
        errors.append(str(e))
    
    # Check database path is writable
    try:
        db_path = get_env_var('DATABASE_PATH', 'data.db')
        db_dir = os.path.dirname(os.path.abspath(db_path))
        if not os.path.exists(db_dir):
            try:
                os.makedirs(db_dir, exist_ok=True)
            except PermissionError:
                errors.append(f"Cannot create database directory: {db_dir}")
        elif not os.access(db_dir, os.W_OK):
            errors.append(f"Database directory is not writable: {db_dir}")
    except Exception as e:
        errors.append(f"Database path validation error: {e}")
    
    if errors:
        error_msg = "Environment configuration errors:\n" + "\n".join(f"  - {error}" for error in errors)
        raise EnvironmentConfigError(error_msg)
    
    return True

################################################################################################
# API CONFIGURATION
################################################################################################
# Load API key from environment variable - NEVER hardcode this!
POLYGON_API_KEY = get_env_var('POLYGON_API_KEY', required=True)
TICKER = get_env_var('TICKER', 'QQQ', valid_values=['QQQ', 'SPY', 'AAPL', 'TSLA', 'NVDA'])
TIMESPAN = get_env_var('TIMESPAN', 'minute', valid_values=['minute', 'hour', 'day', 'week', 'month'])
MULTIPLIER = get_env_var('MULTIPLIER', '1', var_type=int, min_value=1, max_value=100)
SMA_WINDOW = get_env_var('SMA_WINDOW', '9', var_type=int, min_value=1, max_value=200)
SERIES_TYPE = get_env_var('SERIES_TYPE', 'close', valid_values=['close', 'open', 'high', 'low'])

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
CONTINUOUS_INTERVAL = get_env_var('CONTINUOUS_INTERVAL', '0.1', var_type=float, min_value=0.01, max_value=10.0)
STANDARD_INTERVAL = get_env_var('STANDARD_INTERVAL', '60', var_type=int, min_value=1, max_value=3600)
CUSTOM_INTERVAL_MIN = get_env_var('CUSTOM_INTERVAL_MIN', '1', var_type=int, min_value=1, max_value=60)
CUSTOM_INTERVAL_MAX = get_env_var('CUSTOM_INTERVAL_MAX', '3600', var_type=int, min_value=60, max_value=86400)

# API rate limiting
API_RATE_LIMIT_DELAY = get_env_var('API_RATE_LIMIT_DELAY', '0.1', var_type=float, min_value=0.01, max_value=60.0)
API_MAX_RETRIES = get_env_var('API_MAX_RETRIES', '3', var_type=int, min_value=1, max_value=10)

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
DEFAULT_LOG_LEVEL = get_env_var('DEFAULT_LOG_LEVEL', LOG_LEVEL_MINIMAL, 
                               valid_values=[LOG_LEVEL_MINIMAL, LOG_LEVEL_STANDARD, LOG_LEVEL_VERBOSE])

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
DEBUG_MODE = get_env_var('DEBUG_MODE', 'false', var_type=bool)
DEBUG_LOG_LEVEL = get_env_var('DEBUG_LOG_LEVEL', LOG_LEVEL_VERBOSE, 
                             valid_values=[LOG_LEVEL_MINIMAL, LOG_LEVEL_STANDARD, LOG_LEVEL_VERBOSE])
DEBUG_SKIP_API_CALLS = get_env_var('DEBUG_SKIP_API_CALLS', 'false', var_type=bool)

# Testing configuration
TEST_MODE = get_env_var('TEST_MODE', 'false', var_type=bool)
TEST_DATABASE_PATH = get_env_var('TEST_DATABASE_PATH', 'test_data.db')
MOCK_API_RESPONSES = get_env_var('MOCK_API_RESPONSES', 'false', var_type=bool)

# Run validation on import
validate_environment_config()
