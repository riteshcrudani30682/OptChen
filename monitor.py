"""
Advanced: Continuous Option Chain Monitor
Real-time monitoring with auto-refresh
"""

from nse_option_chain import NSEOptionChain
import time
import os
from datetime import datetime

def clear_screen():
    """Clear console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def monitor_option_chain(symbol="NIFTY", interval=60, atm_range=300):
    """
    Continuously monitor option chain
    
    Parameters:
    -----------
    symbol : str
        Symbol to monitor
    interval : int
        Refresh interval in seconds (default: 60)
    atm_range : int
        ATM strike range (default: 300 points)
    """
    
    nse = NSEOptionChain()
    
    print("="*70)
    print(f"MONITORING {symbol} OPTION CHAIN")
    print(f"Refresh Interval: {interval} seconds")
    print(f"Press Ctrl+C to stop")
    print("="*70)
    print()
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            
            # Clear screen
            clear_screen()
            
            # Fetch data
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching data... (Iteration: {iteration})")
            data = nse.get_option_chain(symbol)
            
            if not data:
                print("❌ Failed to fetch data. Retrying in {} seconds...".format(interval))
                time.sleep(interval)
                continue
            
            # Get summary
            summary = nse.get_market_summary(data)
            
            # Display header
            print("\n" + "="*70)
            print(f"   {symbol} OPTION CHAIN MONITOR")
            print("="*70)
            print(f"Spot Price    : ₹{summary['spot_price']:,.2f}")
            print(f"PCR Ratio     : {summary['pcr']}")
            print(f"Total Call OI : {summary['total_call_oi']:,}")
            print(f"Total Put OI  : {summary['total_put_oi']:,}")
            print(f"Last Update   : {summary['timestamp']}")
            print("="*70)
            
            # Parse and filter
            df = nse.parse_option_data(data)
            
            if df is not None:
                atm_df = nse.filter_atm_strikes(df, summary['spot_price'], atm_range)
                
                print("\nATM STRIKES (±{} points):".format(atm_range))
                print()
                
                # Display key columns only
                display_cols = [
                    'Call_OI', 'Call_Chng_OI', 'Call_LTP', 
                    'Strike',
                    'Put_LTP', 'Put_Chng_OI', 'Put_OI'
                ]
                
                print(atm_df[display_cols].to_string(index=False))
                
                # Calculate max pain
                max_pain_strike = atm_df.loc[
                    (atm_df['Call_OI'] + atm_df['Put_OI']).idxmax(), 
                    'Strike'
                ]
                print(f"\n🎯 Max Pain Strike: {max_pain_strike}")
                
                # Identify highest OI
                max_call_oi_strike = atm_df.loc[atm_df['Call_OI'].idxmax(), 'Strike']
                max_put_oi_strike = atm_df.loc[atm_df['Put_OI'].idxmax(), 'Strike']
                
                print(f"📞 Max Call OI: {max_call_oi_strike}")
                print(f"📉 Max Put OI: {max_put_oi_strike}")

                # Save with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_dir = os.path.join(os.getcwd(), "NSE_OptionChain")
                os.makedirs(output_dir, exist_ok=True)
                filename = os.path.join(output_dir, f"monitor_{symbol}_{timestamp}.csv")
                nse.save_to_csv(atm_df, filename)
            
            print("\n" + "="*70)
            print(f"Next refresh in {interval} seconds...")
            print("="*70)
            
            # Wait before next iteration
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print("\n\n✅ Monitoring stopped by user")
        print(f"Total iterations: {iteration}")
        print("Thank you!")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Monitoring stopped")


if __name__ == "__main__":
    # Configuration
    SYMBOL = "NIFTY"           # Change to BANKNIFTY, FINNIFTY, etc.
    REFRESH_INTERVAL = 60      # Seconds between refreshes
    ATM_RANGE = 300           # Points above/below spot to show
    
    print("\n🚀 Starting Option Chain Monitor...")
    print(f"Symbol: {SYMBOL}")
    print(f"Refresh: Every {REFRESH_INTERVAL} seconds")
    print(f"ATM Range: ±{ATM_RANGE} points")
    print("\nPress Ctrl+C to stop\n")
    
    time.sleep(2)  # Give user time to read
    
    monitor_option_chain(SYMBOL, REFRESH_INTERVAL, ATM_RANGE)
