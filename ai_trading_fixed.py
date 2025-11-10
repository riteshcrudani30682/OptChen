"""
AI-Powered Paper Trading System - Fixed Version
Uses direct HTTP API instead of ollama library for better reliability
"""

import requests
import pandas as pd
import numpy as np
import json
import time
import sqlite3
from datetime import datetime, timedelta
import os

class NSEDataCollector:
    """Collects live NSE option chain data"""
    
    def __init__(self):
        self.base_url = "https://www.nseindia.com"
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9,gu;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Referer': 'https://www.nseindia.com/option-chain',
            'X-Requested-With': 'XMLHttpRequest'
        }
        
    def set_cookies(self):
        try:
            response = self.session.get(self.base_url, headers=self.headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Cookie error: {e}")
            return False
    
    def get_option_chain(self, symbol="NIFTY"):
        if not self.set_cookies():
            return None
        
        url = f"{self.base_url}/api/option-chain-indices?symbol={symbol}"
        
        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Data fetch error: {e}")
            return None
    
    def extract_metrics(self, data):
        """Extract key trading metrics from option chain"""
        if not data or 'records' not in data:
            return None
        
        records = data['records']['data']
        spot_price = data['records']['underlyingValue']
        
        metrics = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'spot_price': spot_price,
            'total_call_oi': 0,
            'total_put_oi': 0,
            'total_call_volume': 0,
            'total_put_volume': 0,
            'call_oi_change': 0,
            'put_oi_change': 0,
            'max_call_oi_strike': 0,
            'max_put_oi_strike': 0,
            'max_call_oi': 0,
            'max_put_oi': 0
        }
        
        for record in records:
            strike = record.get('strikePrice', 0)
            
            if 'CE' in record:
                ce = record['CE']
                call_oi = ce.get('openInterest', 0)
                metrics['total_call_oi'] += call_oi
                metrics['total_call_volume'] += ce.get('totalTradedVolume', 0)
                metrics['call_oi_change'] += ce.get('changeinOpenInterest', 0)
                
                if call_oi > metrics['max_call_oi']:
                    metrics['max_call_oi'] = call_oi
                    metrics['max_call_oi_strike'] = strike
            
            if 'PE' in record:
                pe = record['PE']
                put_oi = pe.get('openInterest', 0)
                metrics['total_put_oi'] += put_oi
                metrics['total_put_volume'] += pe.get('totalTradedVolume', 0)
                metrics['put_oi_change'] += pe.get('changeinOpenInterest', 0)
                
                if put_oi > metrics['max_put_oi']:
                    metrics['max_put_oi'] = put_oi
                    metrics['max_put_oi_strike'] = strike
        
        metrics['pcr_oi'] = round(metrics['total_put_oi'] / metrics['total_call_oi'], 2) if metrics['total_call_oi'] > 0 else 0
        metrics['pcr_volume'] = round(metrics['total_put_volume'] / metrics['total_call_volume'], 2) if metrics['total_call_volume'] > 0 else 0
        
        return metrics


class AITradingAnalyzer:
    """Uses local LLM via direct HTTP API"""
    
    def __init__(self, model_name="gemma3:1b"):
        self.model = model_name
        self.ollama_url = "http://localhost:11434"
        self.db_path = "trading_history.db"
        self.init_database()
        
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                spot_price REAL,
                pcr_oi REAL,
                pcr_volume REAL,
                call_oi_change INTEGER,
                put_oi_change INTEGER,
                max_call_strike REAL,
                max_put_strike REAL
            )
        ''')
