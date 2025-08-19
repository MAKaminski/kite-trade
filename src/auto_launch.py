#!/usr/bin/env python3
"""
Auto-Launch Script for QQQ Trading System
Automatically launches 5 debug terminals without user interaction
"""

import os
import sys
import time
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from launchers.multi_terminal_launcher import MultiTerminalLauncher

def main():
    """Automatically launch all debug terminals"""
    print("🚀 Auto-Launching QQQ Trading System")
    print("=" * 50)
    
    # Clear screen
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Initialize and launch
    launcher = MultiTerminalLauncher()
    
    # Auto-launch with minimal delay
    print("🔄 Launching 5 debug terminals...")
    time.sleep(1)
    
    launcher.launch_all_terminals()

if __name__ == "__main__":
    main()
