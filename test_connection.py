"""
Test Script - Verify NSE Connection and Data Fetch
Run this first to ensure everything works
"""

import sys
import importlib.util

def check_module(module_name):
    """Check if a module is installed"""
    spec = importlib.util.find_spec(module_name)
    return spec is not None

def test_dependencies():
    """Test if all required modules are installed"""
    print("="*60)
    print("TESTING DEPENDENCIES")
    print("="*60)
    
    modules = ['requests', 'pandas']
    all_ok = True
    
    for module in modules:
        if check_module(module):
            print(f"✅ {module} - Installed")
        else:
            print(f"❌ {module} - NOT FOUND")
            all_ok = False
    
    print()
    return all_ok

def test_nse_connection():
    """Test NSE connection"""
    print("="*60)
    print("TESTING NSE CONNECTION")
    print("="*60)
    
    try:
        from nse_option_chain import NSEOptionChain
        
        nse = NSEOptionChain()
        
        # Test cookie setup
        if nse.set_cookies():
            print("✅ Session established with NSE")
        else:
            print("❌ Failed to establish session")
            return False
        
        # Test data fetch
        print("\n📊 Fetching sample data (NIFTY)...")
        data = nse.get_option_chain("NIFTY")
        
        if data:
            print("✅ Data fetched successfully")
            
            # Test summary
            summary = nse.get_market_summary(data)
            if summary:
                print(f"✅ Spot Price: ₹{summary['spot_price']}")
                print(f"✅ PCR: {summary['pcr']}")
            
            # Test parsing
            df = nse.parse_option_data(data)
            if df is not None:
                print(f"✅ Parsed {len(df)} strikes")
            else:
                print("❌ Failed to parse data")
                return False
        else:
            print("❌ Failed to fetch data")
            return False
        
        print()
        return True
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("\n🔍 NSE OPTION CHAIN - CONNECTION TEST")
    print("="*60)
    print()
