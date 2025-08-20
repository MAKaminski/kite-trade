#!/usr/bin/env python3
"""
Trade Signal Generator Service
Generates trade signals based on cross over detection
"""

import sqlite3
from datetime import datetime

# Add src directory to path for imports
import sys
import os
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import constants
from settings.constants import (
    DATABASE_PATH,
    ACTION_BUY_TO_OPEN,
    ACTION_SELL_TO_OPEN,
    ACTION_BUY_TO_CLOSE,
    ACTION_SELL_TO_CLOSE
)

class TradeSignalGenerator:
    """Service for generating trade signals"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DATABASE_PATH
        self.init_trade_signals_table()
    
    def init_trade_signals_table(self):
        """Initialize trade signals table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create trade signals table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trade_signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    signal_type TEXT,
                    sma_value REAL,
                    vwap_value REAL,
                    action TEXT,
                    status TEXT DEFAULT 'OPEN'
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"✗ Trade signals table init error: {e}")
    
    def generate_trade_signal(self, cross_over_status: int):
        """Generate trade signal when cross over is detected"""
        if cross_over_status != 1:
            return None
            
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get latest normalized data for trade signal
            cursor.execute('''
                SELECT sma_value, vwap_value 
                FROM normalized_data 
                ORDER BY id DESC 
                LIMIT 1
            ''')
            
            result = cursor.fetchone()
            if result:
                sma_val, vwap_val = result
                
                # Determine signal type and action based on current position
                if sma_val > vwap_val:
                    signal_type = 'SMA ABOVE VWAP - BULLISH CROSS'
                    action = ACTION_BUY_TO_OPEN
                else:
                    signal_type = 'SMA BELOW VWAP - BEARISH CROSS'
                    action = ACTION_SELL_TO_OPEN
                
                # Insert trade signal
                cursor.execute('''
                    INSERT INTO trade_signals (signal_type, sma_value, vwap_value, action)
                    VALUES (?, ?, ?, ?)
                ''', (signal_type, sma_val, vwap_val, action))
                
                conn.commit()
                print(f"  🎯 Trade signal generated: {signal_type}")
                print(f"    Action: {action}")
                print(f"    Entry: SMA=${sma_val:.2f}, VWAP=${vwap_val:.2f}")
                
                return {
                    'signal_type': signal_type,
                    'action': action,
                    'sma_value': sma_val,
                    'vwap_value': vwap_val
                }
            
        except Exception as e:
            print(f"✗ Trade signal generation error: {e}")
            return None
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_open_signals(self):
        """Get all open trade signals"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, signal_type, action, sma_value, vwap_value, entry_time
                FROM trade_signals 
                WHERE status = 'OPEN'
                ORDER BY entry_time DESC
            ''')
            
            signals = cursor.fetchall()
            conn.close()
            
            return signals
            
        except Exception as e:
            print(f"✗ Error fetching open signals: {e}")
            return []
    
    def close_signal(self, signal_id: int, close_action: str = "CLOSE"):
        """Close a trade signal"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE trade_signals 
                SET status = 'CLOSED' 
                WHERE id = ?
            ''', (signal_id,))
            
            conn.commit()
            conn.close()
            print(f"✓ Trade signal {signal_id} closed")
            
        except Exception as e:
            print(f"✗ Error closing signal: {e}")
