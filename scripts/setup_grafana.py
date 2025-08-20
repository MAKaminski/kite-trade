#!/usr/bin/env python3
"""
Grafana Cloud Setup Script for Kite-Trade System
Helps configure and test Grafana Cloud integration
"""

import os
import sys
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("🚀 Grafana Cloud Setup for Kite-Trade System")
    print("=" * 60)
    print()

def check_environment():
    """Check current environment configuration"""
    print("🔧 Checking Environment Configuration...")
    
    grafana_url = os.getenv('GRAFANA_URL')
    grafana_key = os.getenv('GRAFANA_API_KEY')
    
    if grafana_url and grafana_key:
        print("✅ Grafana Cloud credentials found!")
        print(f"   URL: {grafana_url}")
        print(f"   API Key: {grafana_key[:8]}...{grafana_key[-4:]}")
        return True
    else:
        print("❌ Grafana Cloud credentials not found")
        print("   Set GRAFANA_URL and GRAFANA_API_KEY environment variables")
        return False

def print_setup_steps():
    """Print detailed setup steps"""
    print("\n📋 Setup Steps:")
    print("1. Create Grafana Cloud Account:")
    print("   • Go to: https://grafana.com/auth/sign-up/create-user")
    print("   • Choose FREE tier (3 users, 50GB logs/month)")
    print("   • Complete signup process")
    print()
    print("2. Get Your Credentials:")
    print("   • After signup, note your instance URL")
    print("   • Go to Configuration > API Keys")
    print("   • Create a new API key with 'Admin' role")
    print()
    print("3. Set Environment Variables:")
    print("   • Add to your shell profile (.bashrc, .zshrc, etc.):")
    print("     export GRAFANA_URL=https://your-instance.grafana.net")
    print("     export GRAFANA_API_KEY=your_api_key_here")
    print("   • Or create a .env file in project root")
    print()
    print("4. Test Configuration:")
    print("   • Run: python3 src/config/grafana_config.py")
    print("   • Should show 'Configured: Yes'")
    print()
    print("5. Export Dashboards:")
    print("   • Run: python3 src/config/grafana_dashboards.py")
    print("   • Import JSON files into Grafana Cloud")
    print()
    print("6. Start Logging:")
    print("   • Run: python3 src/utils/grafana_logger.py")
    print("   • Check logs/ directory and Grafana Cloud")

def create_env_template():
    """Create .env template file"""
    env_template = """# Grafana Cloud Configuration
# Replace with your actual values from grafana.com
GRAFANA_URL=https://your-instance.grafana.net
GRAFANA_API_KEY=your_api_key_here

# Environment Configuration
ENVIRONMENT=development
HOSTNAME=kite-trade-system

# Polygon.io API (if you have it)
POLYGON_API_KEY=your_polygon_api_key_here

# Database Configuration
DATABASE_PATH=data/kite_trade.db
BACKUP_DATABASE_PATH=data/kite_trade_backup.db

# Trading Configuration
TICKER=QQQ
TIMESPAN=minute
MULTIPLIER=1
SMA_WINDOW=9
SERIES_TYPE=close

# Execution Modes
DEFAULT_EXECUTION_MODE=continuous
CONTINUOUS_INTERVAL=0.1
STANDARD_INTERVAL=60

# API Rate Limiting
API_RATE_LIMIT_DELAY=0.1
API_MAX_RETRIES=3

# Logging Configuration
DEFAULT_LOG_LEVEL=minimal
LOG_FORMAT_MINIMAL=✓ {message}
LOG_FORMAT_ERROR=✗ {message}
LOG_FORMAT_INFO=ℹ {message}

# Performance Configuration
MAX_MEMORY_USAGE_MB=512
GARBAGE_COLLECTION_INTERVAL=300
DATABASE_CLEANUP_INTERVAL=3600
MAX_DATABASE_SIZE_MB=100

# Development Configuration
DEBUG_MODE=true
DEBUG_LOG_LEVEL=info
"""
    
    env_file = Path('.env')
    if not env_file.exists():
        with open(env_file, 'w') as f:
            f.write(env_template)
        print("✅ Created .env template file")
        print("   Edit it with your actual Grafana Cloud credentials")
    else:
        print("⚠️  .env file already exists")
        print("   Make sure it contains your Grafana Cloud credentials")

def test_integration():
    """Test Grafana Cloud integration"""
    print("\n🧪 Testing Grafana Cloud Integration...")
    
    try:
        # Test configuration
        sys.path.append('src/config')
        from grafana_config import get_grafana_config
        
        config = get_grafana_config()
        if config.is_enabled():
            print("✅ Configuration test passed!")
            
            # Test logger
            sys.path.append('src/utils')
            from grafana_logger import get_logger
            
            logger = get_logger("SetupTest")
            logger.info("🚀 Grafana Cloud integration test successful!")
            logger.api_call("/test", "GET", 200, 0.125)
            logger.performance("test_operation", 0.045)
            
            print("✅ Logger test passed!")
            print("📊 Check your Grafana Cloud instance for logs")
            
        else:
            print("❌ Configuration test failed")
            print("   Set GRAFANA_URL and GRAFANA_API_KEY environment variables")
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        print("   Make sure all dependencies are installed")

def main():
    """Main setup function"""
    print_banner()
    
    # Check current configuration
    is_configured = check_environment()
    
    if not is_configured:
        print_setup_steps()
        create_env_template()
    else:
        print("\n🎯 Testing existing configuration...")
        test_integration()
    
    print("\n" + "=" * 60)
    print("🚀 Setup complete! Follow the steps above to get started.")
    print("📚 For more help, visit: https://grafana.com/docs/grafana-cloud/")

if __name__ == "__main__":
    main()
