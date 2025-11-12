import requests
import pandas as pd
import json
from datetime import datetime
import time
import os

class NSEOptionChain:
    """NSE Option Chain Data Fetcher - Indian Market"""
    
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
        self.cookies_set = False
        
    def set_cookies(self):
        """NSE homepage visit karke cookies set karo"""
        try:
            print("🔄 Setting up session with NSE...")
            response = self.session.get(
                self.base_url,
                headers=self.headers,
                timeout=10
            )
            self.cookies_set = response.status_code == 200
            
            if self.cookies_set:
                print("✅ Session established successfully")
            else:
                print(f"❌ Failed with status: {response.status_code}")
                
            return self.cookies_set
            
        except Exception as e:
            print(f"❌ Cookie setup error: {e}")
            return False
    
    def get_option_chain(self, symbol="NIFTY", expiry_date=None):
        """
        Option chain data fetch karo
        
        Parameters:
        -----------
        symbol : str
            'NIFTY', 'BANKNIFTY', 'FINNIFTY', 'MIDCPNIFTY' ya stock name
        expiry_date : str, optional
            Specific expiry date (format: 'DD-MMM-YYYY')
        
        Returns:
        --------
        dict : Complete option chain data
        """
        # Pehle cookies set karo
        if not self.cookies_set:
            if not self.set_cookies():
                print("❌ Failed to initialize session")
                return None
        
        # URL banao based on symbol type
        if symbol in ['NIFTY', 'BANKNIFTY', 'FINNIFTY', 'MIDCPNIFTY']:
            url = f"{self.base_url}/api/option-chain-indices?symbol={symbol}"
        else:
            # Stock options ke liye
            url = f"{self.base_url}/api/option-chain-equities?symbol={symbol}"
        
        try:
            print(f"📊 Fetching {symbol} option chain...")
            
            # Data fetch karo
            response = self.session.get(url, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Data fetched successfully!")
                return data
            else:
                print(f"❌ Error: Status code {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("❌ Request timeout - NSE server slow hai")
            return None
        except requests.exceptions.ConnectionError:
            print("❌ Connection error - Internet check karo")
            return None
        except Exception as e:
            print(f"❌ Request error: {e}")
            return None
    
    def parse_option_data(self, data):
        """Raw JSON ko readable DataFrame mein convert karo"""
        
        if not data or 'records' not in data:
            print("❌ Invalid data format")
            return None
        
        records = data['records']['data']
        
        rows = []
        for record in records:
            row = {}
            
            # Strike Price
            row['Strike'] = record.get('strikePrice', 0)
            
            # Call Options (CE) Data
            if 'CE' in record:
                ce = record['CE']
                row['Call_OI'] = ce.get('openInterest', 0)
                row['Call_Chng_OI'] = ce.get('changeinOpenInterest', 0)
                row['Call_Volume'] = ce.get('totalTradedVolume', 0)
                row['Call_IV'] = round(ce.get('impliedVolatility', 0), 2)
                row['Call_LTP'] = ce.get('lastPrice', 0)
                row['Call_Chng'] = round(ce.get('change', 0), 2)
                row['Call_Bid_Qty'] = ce.get('bidQty', 0)
                row['Call_Bid'] = ce.get('bidprice', 0)
                row['Call_Ask'] = ce.get('askPrice', 0)
                row['Call_Ask_Qty'] = ce.get('askQty', 0)
            else:
                # Agar CE nahi hai toh 0 set karo
                row['Call_OI'] = 0
                row['Call_Chng_OI'] = 0
                row['Call_Volume'] = 0
                row['Call_IV'] = 0
                row['Call_LTP'] = 0
                row['Call_Chng'] = 0
                row['Call_Bid_Qty'] = 0
                row['Call_Bid'] = 0
                row['Call_Ask'] = 0
                row['Call_Ask_Qty'] = 0
            
            # Put Options (PE) Data
            if 'PE' in record:
                pe = record['PE']
                row['Put_Bid_Qty'] = pe.get('bidQty', 0)
                row['Put_Bid'] = pe.get('bidprice', 0)
                row['Put_Ask'] = pe.get('askPrice', 0)
                row['Put_Ask_Qty'] = pe.get('askQty', 0)
                row['Put_Chng'] = round(pe.get('change', 0), 2)
                row['Put_LTP'] = pe.get('lastPrice', 0)
                row['Put_IV'] = round(pe.get('impliedVolatility', 0), 2)
                row['Put_Volume'] = pe.get('totalTradedVolume', 0)
                row['Put_Chng_OI'] = pe.get('changeinOpenInterest', 0)
                row['Put_OI'] = pe.get('openInterest', 0)
            else:
                # Agar PE nahi hai toh 0 set karo
                row['Put_Bid_Qty'] = 0
                row['Put_Bid'] = 0
                row['Put_Ask'] = 0
                row['Put_Ask_Qty'] = 0
                row['Put_Chng'] = 0
                row['Put_LTP'] = 0
                row['Put_IV'] = 0
                row['Put_Volume'] = 0
                row['Put_Chng_OI'] = 0
                row['Put_OI'] = 0
            
            rows.append(row)
        
        # DataFrame banao
        df = pd.DataFrame(rows)
        
        # Column order set karo (Call -> Strike -> Put)
        columns_order = [
            'Call_OI', 'Call_Chng_OI', 'Call_Volume', 'Call_IV',
            'Call_LTP', 'Call_Chng', 'Call_Bid_Qty', 'Call_Bid',
            'Call_Ask', 'Call_Ask_Qty',
            'Strike',
            'Put_Bid_Qty', 'Put_Bid', 'Put_Ask', 'Put_Ask_Qty',
            'Put_Chng', 'Put_LTP', 'Put_IV', 'Put_Volume',
            'Put_Chng_OI', 'Put_OI'
        ]
        
        df = df[columns_order]
        
        print(f"✅ Parsed {len(df)} strike prices")
        return df
    
    def get_market_summary(self, data):
        """Market summary nikalo"""
        
        if not data or 'records' not in data:
            return None
        
        summary = {}
        
        # Underlying value (Spot price)
        summary['spot_price'] = data['records'].get('underlyingValue', 0)
        
        # Expiry dates
        summary['expiry_dates'] = data['records'].get('expiryDates', [])
        
        # Timestamp
        summary['timestamp'] = data['records'].get('timestamp', '')
        
        # PCR calculation (Put-Call Ratio)
        total_call_oi = 0
        total_put_oi = 0
        
        for record in data['records']['data']:
            if 'CE' in record:
                total_call_oi += record['CE'].get('openInterest', 0)
            if 'PE' in record:
                total_put_oi += record['PE'].get('openInterest', 0)
        
        summary['total_call_oi'] = total_call_oi
        summary['total_put_oi'] = total_put_oi
        
        if total_call_oi > 0:
            summary['pcr'] = round(total_put_oi / total_call_oi, 2)
        else:
            summary['pcr'] = 0
        
        return summary
    
    def save_to_csv(self, df, filename="option_chain.csv"):
        """DataFrame ko CSV file mein save karo"""
        try:
            # Create directory if it doesn't exist
            directory = os.path.dirname(filename)
            if directory:
                os.makedirs(directory, exist_ok=True)

            df.to_csv(filename, index=False)
            print(f"✅ Data saved to: {filename}")
            return True
        except Exception as e:
            print(f"❌ Save error: {e}")
            return False

    def filter_atm_strikes(self, df, spot_price, range_points=500):
        """
        ATM (At The Money) strikes filter karo
        
        Parameters:
        -----------
        df : DataFrame
            Complete option chain
        spot_price : float
            Current spot price
        range_points : int
            Kitne points upar-niche dikhane hain
        
        Returns:
        --------
        DataFrame : Filtered ATM strikes
        """
        lower = spot_price - range_points
        upper = spot_price + range_points
        
        filtered = df[(df['Strike'] >= lower) & (df['Strike'] <= upper)]
        print(f"✅ Filtered ATM strikes: {len(filtered)} strikes")
        
        return filtered


# Main execution function
def main():
    """Main function - Example usage"""
    
    print("=" * 60)
    print("NSE OPTION CHAIN DATA FETCHER")
    print("By: Indian Trader")
    print("=" * 60)
    print()
    
    # NSE Object banao
    nse = NSEOptionChain()
    
    # Menu
    print("Available Symbols:")
    print("1. NIFTY")
    print("2. BANKNIFTY")
    print("3. FINNIFTY")
    print("4. MIDCPNIFTY")
    print("5. Custom Stock")
    print()
    
    choice = input("Enter choice (1-5): ").strip()
    
    symbols = {
        '1': 'NIFTY',
        '2': 'BANKNIFTY',
        '3': 'FINNIFTY',
        '4': 'MIDCPNIFTY'
    }
    
    if choice in symbols:
        symbol = symbols[choice]
    elif choice == '5':
        symbol = input("Enter stock symbol (e.g., RELIANCE): ").strip().upper()
    else:
        print("❌ Invalid choice!")
        return
    
    print()
    
    # Data fetch karo
    data = nse.get_option_chain(symbol)
    
    if not data:
        print("❌ Failed to fetch data. Possible reasons:")
        print("   - Internet connection issue")
        print("   - NSE server down")
        print("   - Rate limited (try after 2 minutes)")
        return
    
    print()
    
    # Market summary nikalo
    summary = nse.get_market_summary(data)
    
    if summary:
        print("=" * 60)
        print("MARKET SUMMARY")
        print("=" * 60)
        print(f"Symbol: {symbol}")
        print(f"Spot Price: ₹{summary['spot_price']}")
        print(f"PCR (Put-Call Ratio): {summary['pcr']}")
        print(f"Total Call OI: {summary['total_call_oi']:,}")
        print(f"Total Put OI: {summary['total_put_oi']:,}")
        print(f"Timestamp: {summary['timestamp']}")
        print(f"Available Expiries: {len(summary['expiry_dates'])}")
        print("=" * 60)
        print()
    
    # Parse data
    df = nse.parse_option_data(data)
    
    if df is not None:
        # Filter ATM strikes
        atm_df = nse.filter_atm_strikes(df, summary['spot_price'], range_points=500)
        
        print()
        print("ATM STRIKES (±500 points):")
        print()
        print(atm_df.to_string(index=False))
        print()

        # Save full data to CSV
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(os.getcwd(), "NSE_OptionChain")
        os.makedirs(output_dir, exist_ok=True)

        filename = os.path.join(output_dir, f"{symbol}_{timestamp}.csv")
        nse.save_to_csv(df, filename)

        # Save ATM data separately
        atm_filename = os.path.join(output_dir, f"{symbol}_ATM_{timestamp}.csv")
        nse.save_to_csv(atm_df, atm_filename)
        
        print()
        print("✅ Analysis complete!")
        print(f"📁 Full data: {filename}")
        print(f"📁 ATM data: {atm_filename}")
    else:
        print("❌ Failed to parse data")


if __name__ == "__main__":
    main()
