"""
AI-Powered Paper Trading System
Uses local LLM (Ollama) for market analysis and decision making
"""

import requests
import pandas as pd
import numpy as np
import json
import time
import sqlite3
from datetime import datetime, timedelta
import os
import socket
import urllib3
from urllib3.util import Retry
from requests.adapters import HTTPAdapter
import logging

class NSEDataCollector:
    """Collects live NSE option chain data"""
    
    def __init__(self):
        self.base_url = "https://www.nseindia.com"
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9,gu;q=0.8',
            # Prefer gzip/deflate over brotli to allow requests to auto-decompress
            'Accept-Encoding': 'gzip, deflate',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Referer': 'https://www.nseindia.com/option-chain',
            'X-Requested-With': 'XMLHttpRequest'
        }
        # Add some additional browser-like headers to reduce anti-bot responses
        self.headers.update({
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Dest': 'empty',
            'Origin': 'https://www.nseindia.com',
            'sec-ch-ua': '"Chromium";v="137", "Not;A=Brand";v="24"',
            'sec-ch-ua-platform': '"Windows"'
        })
        # Ensure session uses these headers by default
        self.session.headers.update(self.headers)
        
    def set_cookies(self):
        # Try a couple of times to warm up the session and get cookies
        try:
            for attempt in range(3):
                try:
                    response = self.session.get(self.base_url, headers=self.headers, timeout=10)
                    if response.status_code == 200:
                        # store cookies in the session automatically
                        return True
                except Exception as e:
                    # small backoff and retry
                    time.sleep(1 + attempt)
            return False
        except Exception as e:
            print(f"Cookie error: {e}")
            return False
    
    def get_option_chain(self, symbol="NIFTY"):
        if not self.set_cookies():
            return None
        
        url = f"{self.base_url}/api/option-chain-indices?symbol={symbol}"
        # Request the option chain with a few retries and clearer error reporting
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            try:
                response = self.session.get(url, headers=self.headers, timeout=10)
            except Exception as e:
                print(f"Data fetch error (request failed, attempt {attempt}): {e}")
                time.sleep(1 * attempt)
                continue

            if response.status_code != 200:
                print(f"Data fetch error: HTTP {response.status_code} (attempt {attempt})")
                # print a short snippet to help debugging
                snippet = (response.text or '')[:400].replace('\n', ' ')
                if snippet:
                    print(f"Response snippet: {snippet}")
                time.sleep(1 * attempt)
                continue

            # Try to parse JSON; if parsing fails, show response text for debugging
            try:
                return response.json()
            except ValueError as e:
                # JSON decode failed; likely binary/HTML or empty response
                content = response.content or b''
                print(f"Data fetch error: JSON decode failed: {e}")
                print("Response headers:", response.headers)
                print(f"Response content length: {len(content)} bytes")
                # show first bytes as hex to help identify content type
                try:
                    print("First 200 bytes (hex):", content[:200].hex())
                except Exception:
                    pass

                # Try to show a best-effort textual view
                try:
                    txt = content.decode('utf-8', errors='replace')
                    print("As UTF-8 (first 800 chars):")
                    print(txt[:800])
                except Exception:
                    pass

                # Try to decompress common encodings if present
                try:
                    brotli = __import__('brotli')
                    dec = brotli.decompress(content)
                    print("Brotli-decompressed (first 800 chars):")
                    print(dec.decode('utf-8', errors='replace')[:800])
                except Exception:
                    pass

                try:
                    import gzip
                    dec = gzip.decompress(content)
                    print("Gzip-decompressed (first 800 chars):")
                    print(dec.decode('utf-8', errors='replace')[:800])
                except Exception:
                    pass

                return None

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
        
        # Calculate PCR and other indicators
        metrics['pcr_oi'] = round(metrics['total_put_oi'] / metrics['total_call_oi'], 2) if metrics['total_call_oi'] > 0 else 0
        metrics['pcr_volume'] = round(metrics['total_put_volume'] / metrics['total_call_volume'], 2) if metrics['total_call_volume'] > 0 else 0
        
        return metrics


class AITradingAnalyzer:
    """Uses local LLM to analyze market data and generate signals"""
    
    def __init__(self, model_name="llama3.2:3b"):
        self.model = model_name
        self.db_path = "trading_history.db"
        self.init_database()
        
        # Setup requests session with retries
        self.session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[408, 429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        # setup logger
        self.logger = logging.getLogger('ai_trading')
        if not logging.getLogger().handlers:
            logging.basicConfig(level=logging.INFO, filename='ai_bot.log',
                                format='%(asctime)s %(levelname)s %(name)s: %(message)s')
        self.logger.info(f"AITradingAnalyzer initialized with model={self.model}")
        
    def init_database(self):
        """Initialize SQLite database for storing trading history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                signal TEXT,
                entry_price REAL,
                exit_price REAL,
                profit_loss REAL,
                ai_reasoning TEXT,
                status TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                trade_id INTEGER,
                market_condition TEXT,
                decision TEXT,
                outcome TEXT,
                lesson_learned TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_market_data(self, metrics):
        """Save market data to database"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO market_data 
                (timestamp, spot_price, pcr_oi, pcr_volume, call_oi_change, put_oi_change, max_call_strike, max_put_strike)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                metrics['timestamp'],
                metrics['spot_price'],
                metrics['pcr_oi'],
                metrics['pcr_volume'],
                metrics['call_oi_change'],
                metrics['put_oi_change'],
                metrics['max_call_oi_strike'],
                metrics['max_put_oi_strike']
            ))
            conn.commit()
            if hasattr(self, 'logger'):
                self.logger.info(f"Saved market data at {metrics['timestamp']} spot={metrics['spot_price']}")
        finally:
            if conn:
                conn.close()
    
    def get_historical_context(self, limit=10):
        """Get recent market data for context"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp, spot_price, pcr_oi, call_oi_change, put_oi_change
            FROM market_data
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        
        data = cursor.fetchall()
        conn.close()
        
        return data
    
    def analyze_with_ai(self, current_metrics):
        """Use LLM to analyze market and generate trading signal"""
        
        # Get historical context
        history = self.get_historical_context(5)
        
        # Create prompt for LLM
        prompt = f"""You are an expert options trader analyzing NSE market data.

Current Market Data:
- Spot Price: ₹{current_metrics['spot_price']}
- PCR (OI): {current_metrics['pcr_oi']}
- PCR (Volume): {current_metrics['pcr_volume']}
- Call OI Change: {current_metrics['call_oi_change']:,}
- Put OI Change: {current_metrics['put_oi_change']:,}
- Max Call OI Strike: {current_metrics['max_call_oi_strike']}
- Max Put OI Strike: {current_metrics['max_put_oi_strike']}

Historical Trend (Last 5 readings):
"""
        
        for i, h in enumerate(history):
            prompt += f"\n{i+1}. Time: {h[0]} | Spot: ₹{h[1]} | PCR: {h[2]} | Call OI Δ: {h[3]:,} | Put OI Δ: {h[4]:,}"
        
        prompt += """

Based on this data, provide:
1. Market Sentiment (BULLISH/BEARISH/NEUTRAL)
2. Trading Signal (BUY CALL/BUY PUT/STAY OUT)
3. Reasoning (2-3 sentences)
4. Risk Level (LOW/MEDIUM/HIGH)

Format your response as JSON:
{
    "sentiment": "BULLISH",
    "signal": "BUY CALL",
    "reasoning": "your reasoning here",
    "risk": "MEDIUM"
}
"""
        
        try:
            # Call Ollama API directly using requests with retries
            api_url = "http://localhost:11434/api/generate"  # Using generate endpoint instead of chat
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False  # Request complete response
            }
            
            response = self.session.post(api_url, json=payload, timeout=60)  # Increased timeout
            response.raise_for_status()
            
            # Parse response
            ai_response = response.json().get('response', '')
            
            # Extract JSON from response
            import re
            json_match = re.search(r'\{[^}]+\}', ai_response, re.DOTALL)
            
            if json_match:
                try:
                    result = json.loads(json_match.group())
                    result['raw_response'] = ai_response
                    
                    # Validate required fields
                    required_fields = ['sentiment', 'signal', 'reasoning', 'risk']
                    if all(field in result for field in required_fields):
                        return result
                except json.JSONDecodeError:
                    pass
            
            # If we couldn't get a valid JSON response, provide a default
            return {
                'sentiment': 'NEUTRAL',
                'signal': 'STAY OUT',
                'reasoning': 'Unable to parse AI response',
                'risk': 'HIGH',
                'raw_response': ai_response
            }
                
        except Exception as e:
            if hasattr(self, 'logger'):
                self.logger.error(f"AI Analysis Error: {e}")
            else:
                print(f"AI Analysis Error: {e}")
            return None
    
    def record_trade(self, signal_data, entry_price, status='OPEN'):
        """Record a paper trade"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO trades 
            (timestamp, signal, entry_price, exit_price, profit_loss, ai_reasoning, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            signal_data['signal'],
            entry_price,
            0,
            0,
            signal_data['reasoning'],
            status
        ))
        
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        if hasattr(self, 'logger'):
            self.logger.info(f"Recorded trade id={trade_id} signal={signal_data['signal']} entry={entry_price}")
        return trade_id
    
    def get_performance_stats(self):
        """Get trading performance statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN profit_loss > 0 THEN 1 ELSE 0 END) as winning_trades,
                SUM(profit_loss) as total_pnl,
                AVG(profit_loss) as avg_pnl
            FROM trades
            WHERE status = 'CLOSED'
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        
        if stats[0] > 0:
            return {
                'total_trades': stats[0],
                'winning_trades': stats[1],
                'win_rate': round((stats[1] / stats[0]) * 100, 2),
                'total_pnl': round(stats[2], 2),
                'avg_pnl': round(stats[3], 2)
            }
        return None


class PaperTradingBot:
    """Main bot that orchestrates data collection, AI analysis, and paper trading"""
    
    def __init__(self, symbol="NIFTY", model_name="llama3.2:3b"):
        self.symbol = symbol
        self.data_collector = NSEDataCollector()
        self.ai_analyzer = AITradingAnalyzer(model_name)
        self.capital = 100000  # Starting capital
        self.current_position = None
        # Running flag to allow external controllers (GUI) to stop the loop
        self._running = False
        
    def display_dashboard(self, metrics, ai_signal, stats):
        """Display trading dashboard"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("=" * 80)
        print(f"{'🤖 AI PAPER TRADING BOT':^80}")
        print("=" * 80)
        
        # Market Data
        print(f"\n📊 MARKET DATA - {self.symbol}")
        print("-" * 80)
        print(f"⏰ Time: {metrics['timestamp']}")
        print(f"💹 Spot Price: ₹{metrics['spot_price']:.2f}")
        print(f"📈 PCR (OI): {metrics['pcr_oi']}  |  PCR (Vol): {metrics['pcr_volume']}")
        print(f"📞 Call OI Change: {metrics['call_oi_change']:,}")
        print(f"📗 Put OI Change: {metrics['put_oi_change']:,}")
        
        # AI Analysis
        if ai_signal:
            print(f"\n🤖 AI ANALYSIS")
            print("-" * 80)
            print(f"Sentiment: {ai_signal['sentiment']}")
            print(f"Signal: {ai_signal['signal']}")
            print(f"Risk Level: {ai_signal['risk']}")
            print(f"Reasoning: {ai_signal['reasoning']}")
        
        # Performance Stats
        if stats:
            print(f"\n📈 PERFORMANCE STATS")
            print("-" * 80)
            print(f"Total Trades: {stats['total_trades']}")
            print(f"Win Rate: {stats['win_rate']}%")
            print(f"Total P&L: ₹{stats['total_pnl']:,.2f}")
            print(f"Avg P&L per Trade: ₹{stats['avg_pnl']:,.2f}")
        
        # Current Position
        print(f"\n💼 PORTFOLIO")
        print("-" * 80)
        print(f"Capital: ₹{self.capital:,.2f}")
        if self.current_position:
            print(f"Position: {self.current_position['type']}")
            print(f"Entry: ₹{self.current_position['entry']:.2f}")
        else:
            print("Position: None (Waiting for signal)")
        
        print("=" * 80)
        print("\n[Analysis running every 5 minutes. Press Ctrl+C to stop]")

    def run_once(self):
        """
        Run a single iteration of the trading bot
        Returns: tuple (metrics, ai_signal, stats)
        """
        # Step 1: Collect market data
        raw_data = self.data_collector.get_option_chain(self.symbol)

        if not raw_data:
            print("❌ Failed to fetch data")
            return None, None, None

        metrics = self.data_collector.extract_metrics(raw_data)

        if not metrics:
            print("❌ Failed to extract metrics")
            return None, None, None

        # Step 2: Save data
        self.ai_analyzer.save_market_data(metrics)

        # Step 3: AI Analysis
        ai_signal = self.ai_analyzer.analyze_with_ai(metrics)

        if not ai_signal:
            print("❌ AI analysis failed")
            return metrics, None, None

        # Step 4: Paper Trading Logic
        if ai_signal['signal'] != 'STAY OUT' and not self.current_position:
            # Enter position
            self.current_position = {
                'type': ai_signal['signal'],
                'entry': metrics['spot_price'],
                'timestamp': metrics['timestamp']
            }
            trade_id = self.ai_analyzer.record_trade(ai_signal, metrics['spot_price'])
            print(f"📝 Trade opened: {ai_signal['signal']} at ₹{metrics['spot_price']}")

        # Step 5: Get performance stats
        stats = self.ai_analyzer.get_performance_stats()

        # Step 6: Display dashboard
        self.display_dashboard(metrics, ai_signal, stats)

        return metrics, ai_signal, stats

    def run(self, interval=300):
        """
        Run the paper trading bot
        interval: Analysis interval in seconds (default: 300 = 5 minutes)
        """
        print(f"🚀 Starting AI Paper Trading Bot for {self.symbol}")
        print(f"📊 Using model: {self.ai_analyzer.model}")
        print(f"⏱️  Analysis interval: {interval} seconds")
        print("\nInitializing...\n")
        
        try:
            iteration = 0
            # mark as running so external callers can stop the loop
            self._running = True
            while self._running:
                iteration += 1
                print(f"\n{'='*80}")
                print(f"Iteration #{iteration} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'='*80}")
                
                # Step 1: Collect market data
                print("📥 Fetching market data...")
                raw_data = self.data_collector.get_option_chain(self.symbol)
                
                if not raw_data:
                    print("❌ Failed to fetch data. Retrying in 30 seconds...")
                    time.sleep(30)
                    continue
                
                metrics = self.data_collector.extract_metrics(raw_data)
                
                if not metrics:
                    print("❌ Failed to extract metrics. Retrying...")
                    time.sleep(30)
                    continue
                
                # Step 2: Save data
                self.ai_analyzer.save_market_data(metrics)
                print("✅ Market data saved")
                
                # Step 3: AI Analysis
                print("🤖 Running AI analysis...")
                ai_signal = self.ai_analyzer.analyze_with_ai(metrics)
                
                if not ai_signal:
                    print("❌ AI analysis failed. Retrying...")
                    time.sleep(30)
                    continue
                
                print(f"✅ AI Signal: {ai_signal['signal']}")
                
                # Step 4: Paper Trading Logic
                if ai_signal['signal'] != 'STAY OUT' and not self.current_position:
                    # Enter position
                    self.current_position = {
                        'type': ai_signal['signal'],
                        'entry': metrics['spot_price'],
                        'timestamp': metrics['timestamp']
                    }
                    trade_id = self.ai_analyzer.record_trade(ai_signal, metrics['spot_price'])
                    print(f"📝 Trade opened: {ai_signal['signal']} at ₹{metrics['spot_price']}")
                
                # Step 5: Get performance stats
                stats = self.ai_analyzer.get_performance_stats()
                
                # Step 6: Display dashboard
                self.display_dashboard(metrics, ai_signal, stats)
                
                # Wait for next iteration (but can be interrupted by stop())
                print(f"\n⏳ Waiting {interval} seconds for next analysis...")
                for _ in range(int(interval)):
                    if not self._running:
                        break
                    time.sleep(1)
                
        except KeyboardInterrupt:
            self._running = False
            print("\n\n✅ Bot stopped by user.")
            stats = self.ai_analyzer.get_performance_stats()
            if stats:
                print("\n📊 Final Performance:")
                print(f"Total Trades: {stats['total_trades']}")
                print(f"Win Rate: {stats['win_rate']}%")
                print(f"Total P&L: ₹{stats['total_pnl']:,.2f}")

    def stop(self):
        """Signal the bot to stop its main loop."""
        self._running = False


# Main execution
if __name__ == "__main__":
    print("=" * 80)
    print("🤖 AI-POWERED PAPER TRADING SYSTEM")
    print("=" * 80)
    print("\nThis bot uses local LLM to analyze NSE option chain data")
    print("and make paper trading decisions.\n")
    
    # Check if Ollama is installed
    try:
        import subprocess
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama is installed and running")
            print(f"   Version: {result.stdout.strip()}")
        else:
            raise Exception("Ollama not responding")
    except Exception as e:
        print(f"❌ Ollama connection error: {e}")
        print("\nTroubleshooting:")
        print("1. Check if Ollama is running: ollama serve")
        print("2. Verify model is downloaded: ollama list")
        print("3. Test connection: ollama run llama3.2:3b 'hello'")
        
        retry = input("\nDo you want to continue anyway? (y/n): ").strip().lower()
        if retry != 'y':
            exit(1)
    
    # Configuration
    print("\n📋 Configuration:")
    print("1. NIFTY")
    print("2. BANKNIFTY")
    print("3. FINNIFTY")
    
    choice = input("\nSelect symbol (1-3): ").strip()
    symbol_map = {'1': 'NIFTY', '2': 'BANKNIFTY', '3': 'FINNIFTY'}
    symbol = symbol_map.get(choice, 'NIFTY')
    
    # Auto-detect available models
    print("\n🤖 Detecting available models...")
    try:
        # Call Ollama API directly
        session = requests.Session()
        response = session.get("http://localhost:11434/api/tags", timeout=10)
        response.raise_for_status()
        
        models_data = response.json()
        model_list = sorted(set(m['name'] for m in models_data.get('models', [])))
        
        if not model_list:
            print("❌ No models found! Please download one:")
            print("   ollama pull llama3.2:3b")
            exit(1)
        
        # Filter to show only unique model names and sort them
        print("Available models:")
        for i, model in enumerate(model_list, 1):
            print(f"{i}. {model}")
        
        model_choice = input(f"\nSelect model (1-{len(model_list)}, default: 1): ").strip()
        model_idx = int(model_choice) - 1 if model_choice.isdigit() else 0
        
        if 0 <= model_idx < len(model_list):
            model = model_list[model_idx]
        else:
            model = model_list[0]
            
    except Exception as e:
        print(f"Error detecting models: {e}")
        print("Using default: llama3.2:3b")
        model = 'llama3.2:3b'
    
    print(f"\n✅ Selected model: {model}")
    
    interval = input("\nAnalysis interval in seconds (default: 300): ").strip()
    interval = int(interval) if interval.isdigit() else 300
    
    # Start bot
    bot = PaperTradingBot(symbol=symbol, model_name=model)
    bot.run(interval=interval)
