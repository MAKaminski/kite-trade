#!/usr/bin/env python3
"""
Grafana Cloud Configuration for Kite-Trade System
Centralized configuration management for logging and monitoring
"""

import os
from pathlib import Path
from typing import Optional

class GrafanaConfig:
    """Configuration manager for Grafana Cloud integration"""
    
    def __init__(self):
        self.grafana_url = os.getenv('GRAFANA_URL')
        self.grafana_api_key = os.getenv('GRAFANA_API_KEY')
        self.environment = os.getenv('ENVIRONMENT', 'development')
        self.hostname = os.getenv('HOSTNAME', 'kite-trade-system')
        
        # Validate configuration
        self.is_configured = bool(self.grafana_url and self.grafana_api_key)
        
        if not self.is_configured:
            print("⚠️  Grafana Cloud not configured. Set GRAFANA_URL and GRAFANA_API_KEY environment variables.")
            print("   Get these from: https://grafana.com/auth/sign-up/create-user")
    
    def get_grafana_url(self) -> Optional[str]:
        """Get Grafana Cloud URL"""
        return self.grafana_url
    
    def get_api_key(self) -> Optional[str]:
        """Get Grafana API key"""
        return self.grafana_api_key
    
    def is_enabled(self) -> bool:
        """Check if Grafana Cloud is properly configured"""
        return self.is_configured
    
    def get_environment(self) -> str:
        """Get current environment"""
        return self.environment
    
    def get_hostname(self) -> str:
        """Get system hostname"""
        return self.hostname
    
    def print_setup_instructions(self):
        """Print setup instructions for Grafana Cloud"""
        print("\n🚀 Grafana Cloud Setup Instructions:")
        print("=" * 50)
        print("1. Go to https://grafana.com/auth/sign-up/create-user")
        print("2. Create a free account (3 users, 50GB logs/month)")
        print("3. After signup, get your instance URL and API key")
        print("4. Set environment variables:")
        print("   export GRAFANA_URL=https://your-instance.grafana.net")
        print("   export GRAFANA_API_KEY=your_api_key_here")
        print("5. Or add to your .env file:")
        print("   GRAFANA_URL=https://your-instance.grafana.net")
        print("   GRAFANA_API_KEY=your_api_key_here")
        print("\n📊 Features you'll get:")
        print("   • Real-time metrics monitoring")
        print("   • API performance tracking")
        print("   • Trade signal dashboards")
        print("   • System health monitoring")
        print("   • Alert notifications")
        print("   • Historical metrics analysis")

# Global configuration instance
grafana_config = GrafanaConfig()

def get_grafana_config() -> GrafanaConfig:
    """Get the global Grafana configuration"""
    return grafana_config

if __name__ == "__main__":
    # Print configuration status
    config = get_grafana_config()
    print("🔧 Grafana Cloud Configuration Status:")
    print(f"   Configured: {'✅ Yes' if config.is_enabled() else '❌ No'}")
    print(f"   Environment: {config.get_environment()}")
    print(f"   Hostname: {config.get_hostname()}")
    
    if not config.is_enabled():
        config.print_setup_instructions()
