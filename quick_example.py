"""
Quick Example - NSE Option Chain Fetcher
Direct usage without menu
"""

from nse_option_chain import NSEOptionChain
import time

# Create NSE object
nse = NSEOptionChain()

# Fetch NIFTY data
print("Fetching NIFTY option chain...")
data = nse.get_option_chain("NIFTY")

if data:
    # Get summary
    summary = nse.get_market_summary(data)
    
    print("\n" + "="*50)
    print(f"Spot Price: ₹{summary['spot_price']}")
    print(f"PCR Ratio: {summary['pcr']}")
    print(f"Total Call OI: {summary['total_call_oi']:,}")
    print(f"Total Put OI: {summary['total_put_oi']:,}")
    print("="*50)
    
    # Parse and save
    df = nse.parse_option_data(data)
    
    if df is not None:
        # Filter ATM
        atm_df = nse.filter_atm_strikes(df, summary['spot_price'], 500)
        
        # Display ATM
        print("\nATM Strikes:")
        print(atm_df[['Call_OI', 'Call_LTP', 'Strike', 'Put_LTP', 'Put_OI']].head(10))
        
        # Save
        nse.save_to_csv(df, "nifty_full.csv")
        nse.save_to_csv(atm_df, "nifty_atm.csv")
        
        print("\n✅ Done!")
