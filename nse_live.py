import requests
import pandas as pd
import json
import time
from datetime import datetime
import os

class NSEOptionChainLive:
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
        """Visit homepage first to get cookies"""
        try:
            response = self.session.get(
                self.base_url,
                headers=self.headers,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Cookie setup error: {e}")
            return False
    
    def get_option_chain(self, symbol="NIFTY"):
        """Fetch option chain data"""
        if not self.set_cookies():
            print("Failed to initialize session")
            return None
        
        url = f"{self.base_url}/api/option-chain-indices?symbol={symbol}"
        
        if symbol not in ['NIFTY', 'BANKNIFTY', 'FINNIFTY', 'MIDCPNIFTY']:
            url = f"{self.base_url}/api/option-chain-equities?symbol={symbol}"
        
        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error: Status code {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Request error: {e}")
            return None
    
    def get_key_metrics(self, data):
        """Extract key metrics from option chain"""
        if not data or 'records' not in data:
            return None
        
        records = data['records']['data']
        spot_price = data['records']['underlyingValue']
        
        total_call_oi = 0
        total_put_oi = 0
        total_call_volume = 0
        total_put_volume = 0
        call_oi_change = 0
        put_oi_change = 0
        
        atm_strike = round(spot_price / 50) * 50  # For Nifty/BankNifty
        
        atm_data = {
            'call_ltp': 0,
            'put_ltp': 0,
            'call_iv': 0,
            'put_iv': 0
        }
        
        for record in records:
            strike = record.get('strikePrice', 0)
            
            # Call metrics
            if 'CE' in record:
                ce = record['CE']
                total_call_oi += ce.get('openInterest', 0)
                total_call_volume += ce.get('totalTradedVolume', 0)
                call_oi_change += ce.get('changeinOpenInterest', 0)
                
                # ATM data
                if strike == atm_strike:
                    atm_data['call_ltp'] = ce.get('lastPrice', 0)
                    atm_data['call_iv'] = ce.get('impliedVolatility', 0)
            
            # Put metrics
            if 'PE' in record:
                pe = record['PE']
                total_put_oi += pe.get('openInterest', 0)
                total_put_volume += pe.get('totalTradedVolume', 0)
                put_oi_change += pe.get('changeinOpenInterest', 0)
                
                # ATM data
                if strike == atm_strike:
                    atm_data['put_ltp'] = pe.get('lastPrice', 0)
                    atm_data['put_iv'] = pe.get('impliedVolatility', 0)
        
        pcr_oi = total_put_oi / total_call_oi if total_call_oi > 0 else 0
        pcr_volume = total_put_volume / total_call_volume if total_call_volume > 0 else 0
        
        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'spot_price': spot_price,
            'atm_strike': atm_strike,
            'total_call_oi': total_call_oi,
            'total_put_oi': total_put_oi,
            'pcr_oi': round(pcr_oi, 2),
            'pcr_volume': round(pcr_volume, 2),
            'call_oi_change': call_oi_change,
            'put_oi_change': put_oi_change,
            'atm_call_ltp': atm_data['call_ltp'],
            'atm_put_ltp': atm_data['put_ltp'],
            'atm_call_iv': round(atm_data['call_iv'], 2),
            'atm_put_iv': round(atm_data['put_iv'], 2)
        }
    
    def display_live_data(self, metrics):
        """Display formatted live data"""
        os.system('cls' if os.name == 'nt' else 'clear')  # Clear screen
        
        print("=" * 70)
        print(f"{'NSE OPTION CHAIN LIVE DATA':^70}")
        print("=" * 70)
        print(f"\n⏰ Time: {metrics['timestamp']}")
        print(f"📊 Spot Price: ₹{metrics['spot_price']:.2f}")
        print(f"🎯 ATM Strike: {metrics['atm_strike']}")
        
        print("\n" + "-" * 70)
        print(f"{'OPEN INTEREST DATA':^70}")
        print("-" * 70)
        print(f"📞 Total Call OI:  {metrics['total_call_oi']:,}")
        print(f"📗 Total Put OI:   {metrics['total_put_oi']:,}")
        print(f"📊 PCR (OI):       {metrics['pcr_oi']}")
        print(f"📊 PCR (Volume):   {metrics['pcr_volume']}")
        
        print("\n" + "-" * 70)
        print(f"{'OI CHANGE':^70}")
        print("-" * 70)
        print(f"📞 Call OI Change: {metrics['call_oi_change']:,}")
        print(f"📗 Put OI Change:  {metrics['put_oi_change']:,}")
        
        print("\n" + "-" * 70)
        print(f"{'ATM DATA':^70}")
        print("-" * 70)
        print(f"📞 Call LTP: ₹{metrics['atm_call_ltp']:.2f}  |  IV: {metrics['atm_call_iv']}%")
        print(f"📗 Put LTP:  ₹{metrics['atm_put_ltp']:.2f}  |  IV: {metrics['atm_put_iv']}%")
        
        # Market sentiment
        print("\n" + "-" * 70)
        print(f"{'MARKET SENTIMENT':^70}")
        print("-" * 70)
        
        if metrics['pcr_oi'] > 1.2:
            sentiment = "🟢 BULLISH (High Put writing)"
        elif metrics['pcr_oi'] < 0.8:
            sentiment = "🔴 BEARISH (High Call writing)"
        else:
            sentiment = "🟡 NEUTRAL"
        
        print(f"Sentiment: {sentiment}")
        print("=" * 70)
        print("\n[Press Ctrl+C to stop]")
    
    def start_live_monitoring(self, symbol="NIFTY", interval=30):
        """
        Start live monitoring
        symbol: Stock symbol
        interval: Update interval in seconds (minimum 30 recommended)
        """
        print(f"Starting live monitoring for {symbol}...")
        print(f"Update interval: {interval} seconds")
        print("Fetching data...\n")
        
        try:
            while True:
                data = self.get_option_chain(symbol)
                
                if data:
                    metrics = self.get_key_metrics(data)
                    if metrics:
                        self.display_live_data(metrics)
                        
                        # Save to CSV for historical tracking
                        df = pd.DataFrame([metrics])
                        filename = f'{symbol}_live_data.csv'
                        
                        if os.path.exists(filename):
                            df.to_csv(filename, mode='a', header=False, index=False)
                        else:
                            df.to_csv(filename, mode='w', header=True, index=False)
                else:
                    print("❌ Failed to fetch data. Retrying...")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n\n✅ Live monitoring stopped.")
            print(f"📁 Data saved in: {symbol}_live_data.csv")

# Usage
if __name__ == "__main__":
    nse = NSEOptionChainLive()
    
    # Choose symbol
    print("Select Symbol:")
    print("1. NIFTY")
    print("2. BANKNIFTY")
    print("3. FINNIFTY")
    
    choice = input("\nEnter choice (1-3) or symbol name: ").strip()
    
    symbol_map = {
        '1': 'NIFTY',
        '2': 'BANKNIFTY',
        '3': 'FINNIFTY'
    }
    
    symbol = symbol_map.get(choice, choice.upper())
    
    # Update interval
    interval = input("Enter update interval in seconds (default 30): ").strip()
    interval = int(interval) if interval.isdigit() else 30
    
    # Start monitoring
    nse.start_live_monitoring(symbol, interval)
