# Polygon Trading System

A real-time QQQ trading system that monitors SMA/VWAP crossovers and generates trading signals using Polygon.io data. The system provides comprehensive monitoring, automatic service management, and secure credential handling.

## 🚨 Security Notice

**CRITICAL**: This system handles financial data and API credentials. Please read [docs/SECURITY.md](docs/SECURITY.md) before proceeding.

## 📚 Documentation

- **[docs/README.md](docs/README.md)** - Complete documentation index
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture and design
- **[docs/OBSERVABILITY.md](docs/OBSERVABILITY.md)** - Monitoring and metrics setup
- **[docs/SECURITY.md](docs/SECURITY.md)** - Security considerations and best practices

## 📁 Project Structure

```
kite-trade/
├── README.md                 # Project overview (this file)
├── docs/                     # Complete documentation
├── config/                   # Configuration files and environment
├── data/                     # Database files and Grafana dashboards
├── scripts/                  # Setup and utility scripts
├── src/                      # Source code
├── logs/                     # Application logs
└── venv_py310/              # Python virtual environment
```

### Directory Purposes
- **`config/`** - Environment files, requirements, and project settings
- **`data/`** - SQLite database and exported Grafana dashboards
- **`scripts/`** - Setup tools and utility scripts
- **`docs/`** - Comprehensive system documentation

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Polygon.io API key
- macOS/Linux/Windows

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd kite-trade
   ```

2. **Set up virtual environment**
   ```bash
   python3 -m venv venv_py310
   source venv_py310/bin/activate  # On Windows: venv_py310\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r config/requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy the example configuration to the project root
   cp .env.example .env
   
   # Edit .env with your actual API key
   nano .env  # or use your preferred editor
   ```

5. **Set your Polygon API key**
   ```bash
   # In the .env file (project root), replace:
   POLYGON_API_KEY=your_actual_api_key_here
   ```
   
   **Note**: The `.env` file must be in the project root directory (same level as README.md), not in the config/ subdirectory. The application validates all environment variables on startup and will provide helpful error messages if any issues are found.

### Running the System

#### Single Terminal Mode (Recommended)
```bash
python3 main.py
```

#### Alternative: Direct Module Execution
```bash
python3 -m src.main
```

#### Multi-Terminal Debug Mode
```bash
python3 src/launchers/multi_terminal_launcher.py
```

#### Security Check
```bash
python3 security_check.py
```

## ⚙️ Environment Configuration

The system uses comprehensive environment variable validation with helpful error messages. All configuration is stored in a `.env` file in the project root.

### Required Variables
- `POLYGON_API_KEY`: Your Polygon.io API key (required)

### Optional Variables with Validation
- `TICKER`: Stock ticker to monitor (default: QQQ, valid: QQQ, SPY, AAPL, TSLA, NVDA)
- `TIMESPAN`: Data timespan (default: minute, valid: minute, hour, day, week, month)
- `SMA_WINDOW`: SMA calculation window (default: 9, range: 1-200)
- `DEBUG_MODE`: Enable debug mode (default: false, accepts: true/false)
- `API_RATE_LIMIT_DELAY`: API call delay in seconds (default: 0.1, range: 0.01-60.0)

### Environment Validation
The system automatically validates:
- ✅ Required variables are present
- ✅ Data types are correct (string, integer, float, boolean)
- ✅ Values are within valid ranges
- ✅ API key format is valid
- ✅ Database directory is writable

**Error Example:**
```
EnvironmentConfigError: Environment variable 'TICKER' has invalid value 'INVALID'. 
Valid values are: QQQ, SPY, AAPL, TSLA, NVDA
```

## 🏗️ Architecture

For detailed architecture information, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Core Services
- **PolygonDownloader**: Real-time data collection from Polygon.io
- **Sqlite3Normalizer**: Database normalization and storage
- **CrossOverDetector**: SMA/VWAP crossover detection
- **TradeSignalGenerator**: Trading signal generation
- **ServiceMonitor**: System health monitoring and metrics

### Execution Modes
- **Continuous**: Real-time processing (default, 0.1s intervals)
- **Interval**: Time-based execution (configurable intervals)
- **Ad-hoc**: On-demand processing

### Monitoring & Observability
For comprehensive monitoring setup, see [docs/OBSERVABILITY.md](docs/OBSERVABILITY.md).

- Real-time service health tracking
- Performance metrics and response times
- Error logging and recovery
- System resource usage monitoring
- Thread visibility and management

## 📊 Configuration

### Environment Variables
All configuration is managed through environment variables. See `.env.example` for available options.

### Key Settings
- `POLYGON_API_KEY`: Your Polygon.io API key (required)
- `TICKER`: Stock symbol to monitor (default: QQQ)
- `TIMESPAN`: Data granularity (default: minute)
- `SMA_WINDOW`: Simple Moving Average period (default: 9)
- `DATABASE_PATH`: Database file location (default: data.db)
- `DEFAULT_EXECUTION_MODE`: Service execution pattern (default: continuous)

### Trading Configuration
- `STOP_LOSS_PERCENTAGE`: Stop loss threshold (default: 200%)
- `TAKE_PROFIT_PERCENTAGE`: Take profit threshold (default: 50%)
- `API_RATE_LIMIT_DELAY`: API call delay (default: 0.1s)
- `API_MAX_RETRIES`: Maximum retry attempts (default: 3)

## 🔒 Security Features

- **No hardcoded credentials** in source code
- **Environment variable** configuration with `.env` files
- **Comprehensive .gitignore** to prevent accidental commits
- **Security documentation** in SECURITY.md
- **Automated security checks** with `security_check.py`
- **Credential validation** and error handling

## 📁 Project Structure

```
polygon/
├── src/
│   ├── settings/         # Configuration management (environment-based)
│   ├── services/         # Core trading services
│   ├── monitors/         # System monitoring and health checks
│   ├── launchers/        # Service launchers (single/multi-terminal)
│   ├── trading/          # Trading logic and signal generation
│   ├── utils/            # Utility functions and decorators
│   └── main.py           # Main orchestrator
├── .env                  # Environment variables (not in git)
├── .env.example          # Configuration template
├── .gitignore            # Git exclusions
├── SECURITY.md           # Security guidelines
├── ARCHITECTURE.md       # System architecture documentation
├── security_check.py     # Security validation script
└── requirements.txt      # Python dependencies
```

## 🚨 Important Security Notes

1. **NEVER commit `.env` files** to version control
2. **NEVER commit database files** (`.db` files)
3. **NEVER commit health reports** or monitoring data
4. **Always use environment variables** for sensitive data
5. **Read SECURITY.md** for complete guidelines
6. **Run security_check.py** before any commits

## 🐛 Troubleshooting

### Common Issues

#### "Required environment variable POLYGON_API_KEY is not set"
- Ensure you have created a `.env` file
- Verify the API key is set correctly
- Check that the `.env` file is in the project root
- Ensure `python-dotenv` is installed

#### Database connection errors
- Verify `DATABASE_PATH` in your `.env` file
- Ensure the directory is writable
- Check file permissions
- Verify database file exists

#### API rate limiting
- Adjust `API_RATE_LIMIT_DELAY` in `.env`
- Monitor your Polygon.io usage limits
- Consider upgrading your API plan if needed

#### Environment configuration errors
- **"Required environment variable POLYGON_API_KEY is not set"**:
  - Ensure `.env` file exists in project root (not in config/ directory)
  - Copy `.env.example` to `.env` and fill in your API key
  - Check file permissions on `.env` file
  
- **"Environment variable has invalid value"**:
  - Check the error message for valid values
  - Ensure no extra spaces or quotes around values
  - Boolean values should be: true/false, 1/0, yes/no, on/off
  
- **"POLYGON_API_KEY appears to be invalid"**:
  - Verify your API key from Polygon.io dashboard
  - Ensure the key is at least 10 characters long
  - Check for typos or missing characters

#### Import errors
- **"attempted relative import with no known parent package"**:
  - Use `python3 main.py` (recommended) instead of `python3 src/main.py`
  - Or use `python3 -m src.main` for module execution
  - Relative imports only work when running as a package, not as a script

- **General import issues**:
  - Ensure virtual environment is activated
  - Check that all dependencies are installed
  - Verify Python path includes `src/` directory
  - If using relative imports, run from project root directory

## 📈 Monitoring & Observability

The system includes comprehensive monitoring:
- **Real-time service health** tracking with status updates
- **Performance metrics** including response times and success rates
- **Error logging** with detailed error tracking and recovery
- **System resource usage** monitoring (CPU, memory, threads)
- **Database size** and performance metrics
- **Service uptime** and operational statistics

## 🔄 Development Workflow

1. **Security First**: Review SECURITY.md before making changes
2. **Environment Setup**: Use `.env` for all configuration
3. **Testing**: Test changes without exposing real credentials
4. **Security Check**: Run `security_check.py` before commits
5. **Documentation**: Update relevant documentation files

## 🤝 Contributing

1. **Security First**: Review SECURITY.md before making changes
2. **No Credentials**: Never commit API keys or sensitive data
3. **Environment Variables**: Use environment variables for all configuration
4. **Testing**: Test changes without exposing real credentials
5. **Documentation**: Update README.md, ARCHITECTURE.md, and context.md

## 📄 License

[Your License Here]

## 📞 Support

For security issues, please review SECURITY.md and contact the security team.

---

**Remember**: Security is everyone's responsibility. When in doubt, ask before committing sensitive information.
