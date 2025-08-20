# 🚀 VS Code Debugger Configuration for Kite-Trade

## Quick Start
1. **Press `F5`** to start debugging
2. **Select your configuration** from the dropdown
3. **Set breakpoints** in your code
4. **Debug your trading system!**

## Available Configurations

### Individual Services
- **🚀 SELECT SERVICE** - Default launcher (shows all options)
- **Launch Main** - Main orchestrator
- **Launch Polygon Downloader** - Data collection service
- **Launch Cross Over Detector** - Crossover detection engine
- **Launch Trade Signal Generator** - Signal generation service
- **Launch Data Normalizer** - Database normalization
- **Launch Service Monitor** - Service monitoring
- **Launch Database Monitor** - Database monitoring
- **Launch Standalone Monitor** - Standalone monitoring

### Compound Launches (Multiple Services)
- **🚀 Launch All Services (Full System)** - All 5 core services
- **📊 Launch Core Trading Services** - Polygon, Crossover, Signal Generator
- **🔍 Launch Monitoring Services** - Service, Database, Standalone monitors
- **⚡ Launch Data Pipeline** - Downloader, Normalizer, Database Monitor

## How to Use

### Method 1: F5 Key
1. Press `F5`
2. Select configuration from dropdown
3. Debug starts automatically

### Method 2: Run and Debug Panel
1. Press `Ctrl+Shift+D` (or `Cmd+Shift+D` on Mac)
2. Select configuration from dropdown
3. Click the green play button

### Method 3: Command Palette
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type "Debug: Start Debugging"
3. Select configuration

## Tips
- **Set breakpoints** by clicking in the left margin of your code
- **Use the Debug Console** to inspect variables and run commands
- **Compound launches** run multiple services simultaneously
- **Stop all** with the red stop button
- **Restart** with the restart button

## Troubleshooting
- If no selection appears, check the Debug Console for errors
- Ensure all Python files are in the correct locations
- Check that the virtual environment is activated
- Verify PYTHONPATH is set correctly

## Keyboard Shortcuts
- `F5` - Start debugging
- `F9` - Toggle breakpoint
- `F10` - Step over
- `F11` - Step into
- `Shift+F11` - Step out
- `Shift+F5` - Stop debugging
