#!/usr/bin/env python3
"""
Centralized Constants for QQQ Trading System
All configuration values should be defined here
"""

################################################################################################
# API CONFIGURATION
################################################################################################
POLYGON_API_KEY = '2qRZVfb3yaV3jJrpfAOHsjJJVgdECcwB'
TICKER = "QQQ"
TIMESPAN = "minute"
MULTIPLIER = 1
SMA_WINDOW = 9
SERIES_TYPE = "close"

################################################################################################
# DATABASE CONFIGURATION
################################################################################################
DATABASE_PATH = "data.db"
BACKUP_DATABASE_PATH = "data_backup.db"

################################################################################################
# EXECUTION MODES
################################################################################################
# Service execution patterns
EXECUTION_CONTINUOUS = "continuous"      # Real-time, no delays
EXECUTION_INTERVAL = "interval"          # Time-based execution
EXECUTION_ADHOC = "ad-hoc"              # On-demand execution

# Default execution mode
DEFAULT_EXECUTION_MODE = EXECUTION_CONTINUOUS

################################################################################################
# TIMING CONFIGURATION
################################################################################################
# Intervals in seconds
CONTINUOUS_INTERVAL = 0.1               # Minimal delay for continuous mode
STANDARD_INTERVAL = 60                  # Standard 1-minute intervals
CUSTOM_INTERVAL_MIN = 1                 # Minimum custom interval
CUSTOM_INTERVAL_MAX = 3600              # Maximum custom interval (1 hour)

# API rate limiting
API_RATE_LIMIT_DELAY = 0.1             # Delay between API calls
API_MAX_RETRIES = 3                     # Maximum API retry attempts

################################################################################################
# DATA PROCESSING
################################################################################################
# Batch sizes
BATCH_SIZE_SMALL = 100
BATCH_SIZE_MEDIUM = 1000
BATCH_SIZE_LARGE = 10000

# Data limits
MAX_RECORDS_PER_QUERY = 50000
MAX_HISTORICAL_DAYS = 30

################################################################################################
# LOGGING CONFIGURATION
################################################################################################
# Log levels
LOG_LEVEL_MINIMAL = "minimal"           # Default: essential info only
LOG_LEVEL_STANDARD = "standard"         # Standard logging
LOG_LEVEL_VERBOSE = "verbose"           # Detailed logging for debugging

# Default log level
DEFAULT_LOG_LEVEL = LOG_LEVEL_MINIMAL

# Log formats
LOG_FORMAT_MINIMAL = "✓ {message}"      # Success messages
LOG_FORMAT_ERROR = "✗ {message}"        # Error messages
LOG_FORMAT_INFO = "ℹ {message}"         # Info messages

################################################################################################
# TRADING CONFIGURATION
################################################################################################
# Position management
STOP_LOSS_PERCENTAGE = 200              # 200% stop loss
TAKE_PROFIT_PERCENTAGE = 50             # 50% take profit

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
MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 5
FATAL_ERROR_RESTART_DELAY = 10

# Error thresholds
MAX_CONSECUTIVE_ERRORS = 5
ERROR_RESET_THRESHOLD = 10              # Reset error count after successful operations

################################################################################################
# PERFORMANCE CONFIGURATION
################################################################################################
# Memory management
MAX_MEMORY_USAGE_MB = 512
GARBAGE_COLLECTION_INTERVAL = 100       # Operations between GC calls

# Database optimization
DATABASE_CLEANUP_INTERVAL = 1000        # Records before cleanup
MAX_DATABASE_SIZE_MB = 100              # Maximum database size

################################################################################################
# DEVELOPMENT CONFIGURATION
################################################################################################
# Debug settings
DEBUG_MODE = False
DEBUG_LOG_LEVEL = LOG_LEVEL_VERBOSE
DEBUG_SKIP_API_CALLS = False            # Skip actual API calls during development

# Testing configuration
TEST_MODE = False
TEST_DATABASE_PATH = "test_data.db"
MOCK_API_RESPONSES = False
