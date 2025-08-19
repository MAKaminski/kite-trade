# Debug Terminal Auto-Launch System

## 🚀 Quick Start

To automatically launch all 5 debug terminals:

```bash
cd src
python3 auto_launch.py
```

## 🎯 VS Code Integration

### **Launch from VS Code Debug Panel**

1. **Open VS Code Debug Panel** (`Ctrl+Shift+D` or `Cmd+Shift+D`)
2. **Select "🚀 Auto-Launch 5 Debug Terminals"** from the dropdown
3. **Click the green play button** or press `F5`
4. **All 5 debug terminals will launch automatically!**

### **Quick Launch with Keyboard Shortcut**

- **Windows/Linux**: `Ctrl+Shift+D` → Automatically launches debug terminals
- **macOS**: `Cmd+Shift+D` → Automatically launches debug terminals

*Note: This shortcut works when no debug session is currently running*

### **Individual Service Debugging**

You can also debug individual services from VS Code:

- **🔧 Debug Polygon Data Service** - API data collection
- **🔄 Debug Cross Detection Service** - Crossover detection  
- **🎯 Debug Signal Generator Service** - Trade signals
- **💾 Debug Data Normalizer Service** - Database processing
- **🔍 Debug Main Orchestrator** - System coordination

### **VS Code Benefits**

- **Integrated Debugging**: Set breakpoints, inspect variables
- **Hot Reload**: Restart services without closing terminals
- **Error Tracking**: See errors directly in VS Code
- **Debug Console**: Interactive debugging environment

## 📋 What Gets Launched

The system automatically opens **5 debug terminals**, one for each core service:

### 1. **Main Orchestrator** (`main.py`)
- **Purpose**: Main system coordinator and data flow
- **Terminal**: `QQQ Trading - Main Orchestrator`
- **Function**: Orchestrates all services and runs continuous monitoring

### 2. **Polygon Data Service** (`services/polygon_downloader.py`)
- **Purpose**: Real-time Polygon.io API data collection
- **Terminal**: `QQQ Trading - Polygon Data Service`
- **Function**: Downloads VWAP and SMA data from Polygon API

### 3. **Cross Detection Service** (`services/cross_over_detector.py`)
- **Purpose**: SMA/VWAP crossover detection engine
- **Terminal**: `QQQ Trading - Cross Detection Service`
- **Function**: Detects when SMA crosses above/below VWAP

### 4. **Signal Generator** (`services/trade_signal_generator.py`)
- **Purpose**: Trade signal generation and management
- **Terminal**: `QQQ Trading - Signal Generator`
- **Function**: Generates buy/sell signals based on crossovers

### 5. **Data Normalizer** (`services/sqlite3_normalizer.py`)
- **Purpose**: Database normalization and data processing
- **Terminal**: `QQQ Trading - Data Normalizer`
- **Function**: Processes and stores normalized data

## 🔧 How It Works

1. **Auto-Launch**: Runs `auto_launch.py` which automatically opens 5 terminals
2. **Service Isolation**: Each service runs in its own terminal for clean debugging
3. **Cross-Platform**: Works on macOS, Linux, and Windows
4. **Graceful Shutdown**: Press Ctrl+C in any terminal to close all

## 🎯 Debug Benefits

- **Service Isolation**: Each service runs independently
- **Real-time Monitoring**: See each service's output separately
- **Easy Debugging**: Identify which service has issues
- **Clean Output**: No mixed logging from different services

## 🛑 Stopping All Services

Press **Ctrl+C** in any terminal to gracefully shutdown all services and close all terminals.

## 🔄 Restarting

To restart all services, simply run `python3 auto_launch.py` again.

## 📁 File Structure

```
src/
├── auto_launch.py              # Main auto-launch script
├── launchers/
│   └── multi_terminal_launcher.py  # Terminal management
├── services/                   # Core services
├── monitors/                   # Monitoring services
└── main.py                     # Main orchestrator
```

## 🚨 Troubleshooting

- **Terminal not opening**: Check if Terminal app is accessible
- **Script not found**: Ensure you're running from the `src/` directory
- **Permission denied**: Make sure scripts have execute permissions
- **Import errors**: Verify all dependencies are installed
