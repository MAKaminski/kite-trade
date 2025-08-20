#!/usr/bin/env python3
"""
Cross Over Detector Service
Detects SMA vs VWAP crosses and manages cross over status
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
    BATCH_SIZE_SMALL,
    DATABASE_PATH
)

class CrossOverDetector:
    """Service for detecting SMA vs VWAP crosses"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DATABASE_PATH
        self.init_cross_over_table()
    
    def init_cross_over_table(self):
        """Initialize cross over status table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create cross over status table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cross_over_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sma_value REAL,
                    vwap_value REAL,
                    price_comparison TEXT,
                    cross_over_status INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"✗ Cross over table init error: {e}")
    
    def detect_cross_over(self):
        """Detect if a cross over has occurred between SMA and VWAP"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get latest normalized data for analysis
            cursor.execute('''
                SELECT sma_value, vwap_value 
                FROM normalized_data 
                ORDER BY id DESC 
                LIMIT 2
            ''')
            
            records = cursor.fetchall()
            
            if len(records) >= 2:
                current_record = records[0]
                previous_record = records[1]
                
                current_sma, current_vwap = current_record
                previous_sma, previous_vwap = previous_record
                
                # Determine current price comparison
                if current_sma > current_vwap:
                    current_comparison = 'SMA ABOVE VWAP'
                else:
                    current_comparison = 'SMA BELOW VWAP'
                
                # Determine previous price comparison
                if previous_sma > previous_vwap:
                    previous_comparison = 'SMA ABOVE VWAP'
                else:
                    previous_comparison = 'SMA BELOW VWAP'
                
                # Check for cross over
                cross_over_status = 0
                if current_comparison != previous_comparison:
                    cross_over_status = 1
                    print(f"🔄 CROSS OVER DETECTED!")
                    print(f"  Previous: {previous_comparison}")
                    print(f"  Current:  {current_comparison}")
                    print(f"  🎯 SIGNAL: Open position on nearest ATM 0DTE Option")
                
                # Save cross over status
                cursor.execute('''
                    INSERT INTO cross_over_status (sma_value, vwap_value, price_comparison, cross_over_status)
                    VALUES (?, ?, ?, ?)
                ''', (current_sma, current_vwap, current_comparison, cross_over_status))
                
                conn.commit()
                print(f"  ✓ Cross over status saved: {current_comparison}")
                print(f"    Current: SMA=${current_sma:.2f} | VWAP=${current_vwap:.2f}")
                
                return cross_over_status
            else:
                return 0
                
        except Exception as e:
            print(f"✗ Cross over detection error: {e}")
            return 0
        finally:
            if 'conn' in locals():
                conn.close()
