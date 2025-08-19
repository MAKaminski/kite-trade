# Cursor Development Context & Preferences

## 🎯 **Core Development Principles**

### **1. Modularity First**
- Functions should be as modular as possible
- Single responsibility principle for each function
- Clear separation of concerns between services

### **2. Loop-First Approach**
- Favor loops over complex conditional logic
- Use iterative processing where possible
- Prefer `for` and `while` loops for data processing

### **3. Constants Management**
- All constants should be defined in a specified constants file
- No magic numbers or hardcoded values in functions
- Centralized configuration management

### **4. Service Architecture**
- Identify specific services that will run
- Define execution basis:
  - **Continuous**: Real-time, no delays
  - **Interval**: Time-based execution (e.g., every 60 seconds)
  - **Ad-hoc**: On-demand execution

### **5. Logging Philosophy**
- **Default to minimal logging**
- Only log essential information
- Use clear, concise log messages
- Avoid verbose output unless debugging

### **6. Launcher Behavior**
- **Automatically launch** without user interaction
- No manual mode selection unless explicitly requested
- Default to continuous mode for production use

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
# ✅ Good: Centralized constants
from config import (
    API_KEY,
    DATABASE_PATH,
    PROCESSING_INTERVAL,
    LOG_LEVEL
)

# ❌ Avoid: Hardcoded values
def process_data():
    api_key = "hardcoded_key"  # Bad
    interval = 60  # Magic number
```

### **Service Execution Patterns**
```python
# Continuous Service
class ContinuousService:
    def run(self):
        while True:
            self.process()
            time.sleep(0.1)  # Minimal delay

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

## 📁 **File Structure Preferences**
```
src/
├── config/           # Constants and configuration
├── services/         # Modular service classes
├── utils/           # Utility functions
├── main.py          # Auto-launching orchestrator
└── context.md       # This file
```

## 🚀 **Auto-Launch Requirements**
- Main program should start automatically
- Default to continuous monitoring mode
- Minimal user interaction required
- Graceful error handling and recovery
- Clean shutdown on Ctrl+C

## 📝 **Logging Standards**
```python
# ✅ Minimal logging
print("✓ Data processed")
print("✗ Error occurred")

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
    time.sleep(interval)

# Batch processing loops
for batch in data_batches:
    process_batch(batch)
    store_results(batch)
```

This context should guide all future development decisions in this project.
