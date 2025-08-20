#!/usr/bin/env python3
"""
SQLite3 Normalizer Service
Handles data normalization and storage in SQLite3 database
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
    DATABASE_CLEANUP_INTERVAL,
    MAX_DATABASE_SIZE_MB
)

class Sqlite3Normalizer:
    """Service for normalizing and storing data in SQLite3"""
    
    def __init__(self, db_path: str = None):
        from settings.constants import DATABASE_PATH
        self.db_path = db_path or DATABASE_PATH
        self.record_count = 0
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create VWAP data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vwap_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    value REAL,
                    timestamp REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create SMA data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sma_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    value REAL,
                    timestamp REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create normalized data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS normalized_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sma_value REAL,
                    vwap_value REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            print("✓ Database initialized")
            
        except Exception as e:
            print(f"✗ Database init error: {e}")
    
    def save_vwap_data(self, value: float, timestamp: float):
        """Save VWAP data to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO vwap_data (value, timestamp)
                VALUES (?, ?)
            ''', (value, timestamp))
            
            conn.commit()
            conn.close()
            self.record_count += 1
            
            # Check if cleanup is needed
            if self.record_count % DATABASE_CLEANUP_INTERVAL == 0:
                self._cleanup_old_records()
            
        except Exception as e:
            print(f"✗ VWAP save error: {e}")
    
    def save_sma_data(self, value: float, timestamp: float):
        """Save SMA data to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sma_data (value, timestamp)
                VALUES (?, ?)
            ''', (value, timestamp))
            
            conn.commit()
            conn.close()
            self.record_count += 1
            
        except Exception as e:
            print(f"✗ SMA save error: {e}")
    
    def backfill_normalized_data(self):
        """Backfill process to unify existing SMA and VWAP data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Join SMA and VWAP data by created_at timestamp
            cursor.execute('''
                INSERT INTO normalized_data (sma_value, vwap_value)
                SELECT s.value, v.value
                FROM sma_data s
                LEFT JOIN vwap_data v ON s.created_at = v.created_at
                WHERE v.value IS NOT NULL
                AND NOT EXISTS (
                    SELECT 1 FROM normalized_data n 
                    WHERE n.sma_value = s.value AND n.vwap_value = v.value
                )
            ''')
            
            rows_inserted = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_inserted > 0:
                print(f"✓ Backfill: {rows_inserted} records")
                
        except Exception as e:
            print(f"✗ Backfill error: {e}")
    
    def stream_normalized_data(self, sma_value: float, vwap_value: float):
        """Stream real-time SMA and VWAP data to normalized table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Insert current values
            cursor.execute('''
                INSERT INTO normalized_data (sma_value, vwap_value)
                VALUES (?, ?)
            ''', (sma_value, vwap_value))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"✗ Streaming error: {e}")
    
    def _cleanup_old_records(self):
        """Clean up old records to maintain database size"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Keep only recent records (last 1000)
            for table in ['vwap_data', 'sma_data', 'normalized_data']:
                cursor.execute(f'''
                    DELETE FROM {table} 
                    WHERE id NOT IN (
                        SELECT id FROM {table} 
                        ORDER BY created_at DESC 
                        LIMIT 1000
                    )
                ''')
            
            conn.commit()
            conn.close()
            print("✓ Database cleanup completed")
            
        except Exception as e:
            print(f"✗ Cleanup error: {e}")
