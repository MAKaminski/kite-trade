#!/usr/bin/env python3
"""
Polygon Downloader Service
Handles all data acquisition from Polygon.io API
"""

import requests
from polygon import RESTClient
from datetime import datetime
import pytz
import time

# Add src directory to path for imports
import sys
import os
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import constants
from settings.constants import (
    API_RATE_LIMIT_DELAY,
    API_MAX_RETRIES,
    TIMESPAN,
    MULTIPLIER,
    SMA_WINDOW,
    SERIES_TYPE
)

class PolygonDownloader:
    """Service for downloading data from Polygon.io"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = RESTClient(api_key=api_key)
    
    def get_vwap_data(self, ticker: str = "QQQ"):
        """Get VWAP data from Polygon snapshot endpoint"""
        for attempt in range(API_MAX_RETRIES):
            try:
                url = "https://api.polygon.io/v3/snapshot"
                params = {
                    'ticker': ticker,
                    'order': 'asc',
                    'limit': 1,
                    'sort': 'ticker',
                    'apiKey': self.api_key
                }
                
                response = requests.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get('status') == 'OK' and data.get('results'):
                    result = data['results'][0]
                    vwap_value = result['session']['vwap']
                    vwap_timestamp = result['session']['last_updated']
                    return vwap_value, vwap_timestamp
                else:
                    print(f"✗ VWAP API Error: {data.get('status')}")
                    return None
                    
            except Exception as e:
                if attempt < API_MAX_RETRIES - 1:
                    print(f"✗ VWAP attempt {attempt + 1} failed: {e}")
                    time.sleep(API_RATE_LIMIT_DELAY)
                else:
                    print(f"✗ VWAP fetch failed after {API_MAX_RETRIES} attempts")
                    return None
        
        return None
    
    def get_sma_data(self, ticker: str = "QQQ", window: int = None, timespan: str = None):
        """Get SMA data from Polygon API"""
        # Use constants if not provided
        window = window or SMA_WINDOW
        timespan = timespan or TIMESPAN
        
        for attempt in range(API_MAX_RETRIES):
            try:
                response = self.client.get_sma(
                    ticker=ticker,
                    timespan=timespan,
                    adjusted="true",
                    window=window,
                    series_type=SERIES_TYPE,
                    order="desc",
                    limit=1,
                )
                
                if hasattr(response, 'values') and response.values:
                    sma_value = response.values[0].value
                    sma_timestamp = response.values[0].timestamp
                    return sma_value, sma_timestamp
                else:
                    print("✗ No SMA data available")
                    return None
                    
            except Exception as e:
                if attempt < API_MAX_RETRIES - 1:
                    print(f"✗ SMA attempt {attempt + 1} failed: {e}")
                    time.sleep(API_RATE_LIMIT_DELAY)
                else:
                    print(f"✗ SMA fetch failed after {API_MAX_RETRIES} attempts")
                    return None
        
        return None
