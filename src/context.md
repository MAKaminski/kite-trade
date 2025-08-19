# Polygon Trading System Development Context & Preferences

## 🎯 **Core Development Principles**

### **1. Security First**
- **NEVER** hardcode API keys, passwords, or tokens
- Use environment variables for all sensitive configuration
- Follow SECURITY.md guidelines strictly
- All credentials must be in `.env` files (never committed)

### **2. Modularity First**
- Functions should be as modular as possible
- Single responsibility principle for each function
- Clear separation of concerns between services
- Services should be independently testable

### **3. Loop-First Approach**
- Favor loops over complex conditional logic
- Use iterative processing where possible
- Prefer `for` and `while` loops for data processing
- Batch processing for efficiency

### **4. Constants Management**
- All constants defined in `src/settings/constants.py`
- No magic numbers or hardcoded values in functions
- Centralized configuration management via environment variables
- Use `get_env_var()` function for all configuration

### **5. Service Architecture**
- Identify specific services that will run
- Define execution basis:
  - **Continuous**: Real-time, no delays (default)
  - **Interval**: Time-based execution (e.g., every 60 seconds)
  - **Ad-hoc**: On-demand execution

### **6. Logging Philosophy**
- **Default to minimal logging**
- Only log essential information
- Use clear, concise log messages with symbols (✓, ✗, ℹ)
- Avoid verbose output unless debugging

### **7. Launcher Behavior**
- **Automatically launch** without user interaction
- No manual mode selection unless explicitly requested
- Default to continuous mode for production use
- Support both single and multi-terminal modes

## 🔧 **Implementation Guidelines**

### **Function Design**
```python
# ✅ Good: Modular, single purpose
def process_data_chunk(data):
    """Process a single chunk of data"""
    result = transform_data(data)
    return result

# ❌ Avoid: Monolithic functions
def do_everything():
    """Process, analyze, save, and report everything"""
    # Too many responsibilities
```

### **Loop Usage**
```python
# ✅ Good: Loop-based processing
for item in data_stream:
    result = process_item(item)
    store_result(result)

# ❌ Avoid: Complex nested conditionals
if condition_a and condition_b or (condition_c and not condition_d):
    # Hard to follow logic
```

### **Constants Management**
```python
# ✅ Good: Environment-based constants
from settings.constants import (
    POLYGON_API_KEY,
    DATABASE_PATH,
    PROCESSING_INTERVAL,
    LOG_LEVEL
)

# ❌ Avoid: Hardcoded values
def process_data():
    api_key = "hardcoded_key"  # Bad - Security risk!
    interval = 60  # Magic number
```

### **Service Execution Patterns**
```python
# Continuous Service
class ContinuousService:
    def run(self):
        while True:
            self.process()
            time.sleep(CONTINUOUS_INTERVAL)  # From constants

# Interval Service  
class IntervalService:
    def run(self):
        while True:
            self.process()
            time.sleep(self.interval)

# Ad-hoc Service
class AdhocService:
    def run(self):
        self.process()  # Run once
```

## 📁 **Current File Structure**
```
src/
├── settings/         # Constants and configuration (environment-based)
├── services/         # Modular service classes
├── monitors/         # System monitoring and health checks
├── launchers/        # Service launchers (single/multi-terminal)
├── trading/          # Trading logic and signal generation
├── utils/            # Utility functions and decorators
├── main.py           # Auto-launching orchestrator
└── context.md        # This file
```

## 🚀 **Auto-Launch Requirements**
- Main program should start automatically
- Default to continuous monitoring mode
- Minimal user interaction required
- Graceful error handling and recovery
- Clean shutdown on Ctrl+C
- Support for both single and multi-terminal debugging

## 📝 **Logging Standards**
```python
# ✅ Minimal logging with symbols
print("✓ Data processed successfully")
print("✗ Error occurred during processing")
print("ℹ Starting data collection cycle")

# ❌ Verbose logging  
print("Processing data chunk with ID 12345 at timestamp 2025-01-17 14:30:25")
print("Successfully completed data transformation pipeline step 3 of 7")
```

## 🔄 **Loop Patterns**
```python
# Data processing loops
for record in database_records:
    process_record(record)

# Continuous monitoring loops
while True:
    collect_data()
    analyze_data()
    time.sleep(CONTINUOUS_INTERVAL)

# Batch processing loops
for batch in data_batches:
    process_batch(batch)
    store_results(batch)
```

## 🔒 **Security Requirements**
- All API keys must come from environment variables
- Use `.env` files for local configuration (never committed)
- Database files should not be committed to version control
- Health reports and monitoring data should not be committed
- Run `security_check.py` before any commits

## 🧪 **Testing & Development**
- Use `TEST_MODE=true` in `.env` for development
- Mock API responses when `MOCK_API_RESPONSES=true`
- Test database should be separate from production
- All services should be independently testable

This context should guide all future development decisions in this project.
