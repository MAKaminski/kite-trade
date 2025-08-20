# Environment Configuration Guide

This guide explains how to properly configure environment variables for the QQQ Trading System.

## 📁 File Location

**Important**: The `.env` file must be placed in the **project root directory** (same level as README.md), not in the config/ subdirectory.

```
kite-trade/
├── .env                 ← Environment file goes here
├── .env.example         ← Template file
├── README.md
├── src/
└── config/
```

## 🚀 Quick Setup

1. **Copy the example file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit the .env file**:
   ```bash
   nano .env  # or use your preferred editor
   ```

3. **Set your Polygon API key**:
   ```
   POLYGON_API_KEY=your_actual_api_key_here
   ```

## 🔧 Configuration Variables

### Required Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `POLYGON_API_KEY` | Your Polygon.io API key | ✅ Yes |

### Optional Variables with Validation

| Variable | Default | Valid Values | Description |
|----------|---------|--------------|-------------|
| `TICKER` | QQQ | QQQ, SPY, AAPL, TSLA, NVDA | Stock ticker to monitor |
| `TIMESPAN` | minute | minute, hour, day, week, month | Data timespan |
| `MULTIPLIER` | 1 | 1-100 | Time multiplier |
| `SMA_WINDOW` | 9 | 1-200 | SMA calculation window |
| `SERIES_TYPE` | close | close, open, high, low | Price series type |
| `DEBUG_MODE` | false | true/false | Enable debug mode |
| `API_RATE_LIMIT_DELAY` | 0.1 | 0.01-60.0 | API call delay (seconds) |
| `API_MAX_RETRIES` | 3 | 1-10 | Maximum API retry attempts |

### Advanced Configuration

| Variable | Default | Range/Type | Description |
|----------|---------|------------|-------------|
| `CONTINUOUS_INTERVAL` | 0.1 | 0.01-10.0 | Continuous mode interval (seconds) |
| `STANDARD_INTERVAL` | 60 | 1-3600 | Standard interval (seconds) |
| `DEFAULT_LOG_LEVEL` | minimal | minimal, standard, verbose | Logging level |
| `MAX_MEMORY_USAGE_MB` | 512 | integer | Maximum memory usage |
| `DATABASE_PATH` | data.db | string | Database file path |

## ✅ Validation Features

The system automatically validates all environment variables on startup:

- **Type checking**: Ensures values are correct type (string, integer, float, boolean)
- **Range validation**: Checks numeric values are within valid ranges
- **Value validation**: Verifies values are from allowed lists
- **API key validation**: Checks API key format and length
- **File system checks**: Ensures database directory is writable

## 🚨 Common Error Messages

### "Required environment variable POLYGON_API_KEY is not set"
**Cause**: No .env file or missing API key
**Solution**: 
1. Ensure .env file exists in project root
2. Copy .env.example to .env
3. Set your Polygon API key

### "Environment variable 'TICKER' has invalid value"
**Cause**: Invalid ticker symbol
**Solution**: Use one of: QQQ, SPY, AAPL, TSLA, NVDA

### "POLYGON_API_KEY appears to be invalid"
**Cause**: API key format is incorrect
**Solution**: 
1. Check your Polygon.io dashboard for the correct key
2. Ensure no extra spaces or characters
3. Key should be at least 10 characters long

### "Environment variable 'DEBUG_MODE' has invalid value"
**Cause**: Invalid boolean value
**Solution**: Use: true, false, 1, 0, yes, no, on, off

## 🔒 Security Best Practices

1. **Never commit .env files**: The .env file is in .gitignore
2. **Use .env.example**: Template file for sharing configuration structure
3. **Rotate API keys**: Regularly update your Polygon.io API key
4. **File permissions**: Ensure .env file has restricted permissions (600)

```bash
chmod 600 .env  # Read/write for owner only
```

## 📝 Example .env File

```bash
# API Configuration - REQUIRED
POLYGON_API_KEY=2qRZVfb3yaV3jJrpfAOHsjJJVgdECcwB

# Trading Configuration - OPTIONAL
TICKER=QQQ
TIMESPAN=minute
SMA_WINDOW=9

# Performance Configuration - OPTIONAL
API_RATE_LIMIT_DELAY=0.1
DEBUG_MODE=false

# Database Configuration - OPTIONAL
DATABASE_PATH=data.db
```

## 🐛 Troubleshooting

### Environment not loading
1. Check file location (must be in project root)
2. Verify file permissions
3. Check for syntax errors in .env file
4. Ensure no BOM (Byte Order Mark) in file

### Values not taking effect
1. Restart the application
2. Check for typos in variable names
3. Ensure no extra quotes around values
4. Verify the correct data type

### Import errors
1. Run from project root directory
2. Ensure virtual environment is activated
3. Check Python path includes src/ directory

For more help, see the main [README.md](../README.md) troubleshooting section.
