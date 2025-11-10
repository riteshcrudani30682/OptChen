# NSE Option Chain Data Fetcher 📊

## Overview | विवरण

Complete NSE Option Chain data fetcher for Indian markets with support for NIFTY, BANKNIFTY, FINNIFTY, and individual stocks.

NSE के लिए पूर्ण ऑप्शन चेन डेटा फेचर - NIFTY, BANKNIFTY, FINNIFTY और स्टॉक्स के लिए।

## Features | विशेषताएं

✅ **Live Option Chain Data** - Real-time data from NSE
✅ **Multiple Symbols** - NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, Stocks
✅ **PCR Calculation** - Put-Call Ratio analysis
✅ **ATM Filter** - Focus on At-The-Money strikes
✅ **CSV Export** - Save data for further analysis
✅ **Session Management** - Automatic cookie handling
✅ **Error Handling** - Robust error management

## Installation | इंस्टॉलेशन

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Script
```bash
python nse_option_chain.py
```

## Usage | उपयोग

1. Run the script
2. Select symbol from menu:
   - 1: NIFTY
   - 2: BANKNIFTY
   - 3: FINNIFTY
   - 4: MIDCPNIFTY
   - 5: Custom Stock (e.g., RELIANCE)

3. Data will be displayed and saved automatically

## Output Files | आउटपुट फाइलें

- `SYMBOL_YYYYMMDD_HHMMSS.csv` - Complete option chain
- `SYMBOL_ATM_YYYYMMDD_HHMMSS.csv` - ATM strikes only

## Data Columns | डेटा कॉलम्स

### Call Options (CE)
- `Call_OI` - Open Interest
- `Call_Chng_OI` - Change in OI
- `Call_Volume` - Trading volume
- `Call_IV` - Implied Volatility
- `Call_LTP` - Last Traded Price
- `Call_Chng` - Price change
- `Call_Bid_Qty` - Bid quantity
- `Call_Bid` - Bid price
- `Call_Ask` - Ask price
- `Call_Ask_Qty` - Ask quantity

### Put Options (PE)
- `Put_OI` - Open Interest
- `Put_Chng_OI` - Change in OI
- `Put_Volume` - Trading volume
- `Put_IV` - Implied Volatility
- `Put_LTP` - Last Traded Price
- `Put_Chng` - Price change
- `Put_Bid_Qty` - Bid quantity
- `Put_Bid` - Bid price
- `Put_Ask` - Ask price
- `Put_Ask_Qty` - Ask quantity

### Strike
- `Strike` - Strike price of the option

## Important Notes | महत्वपूर्ण नोट्स

⚠️ **Rate Limiting**
- NSE may block frequent requests
- Add 2-3 minutes delay between requests
- Don't hammer the API during market hours

⚠️ **Market Hours**
- NSE: 9:15 AM - 3:30 PM IST
- Pre-market: 9:00 AM - 9:15 AM IST

⚠️ **Data Accuracy**
- Data is fetched directly from NSE
- 1-2 seconds delay possible
- Verify critical trades manually

⚠️ **Troubleshooting**
If data fetch fails:
1. Check internet connection
2. Wait 2-3 minutes (rate limit)
3. Try different symbol
4. Check if NSE website is accessible

## PCR (Put-Call Ratio) | पीसीआर

- **PCR > 1**: More puts than calls (Bullish sentiment)
- **PCR < 1**: More calls than puts (Bearish sentiment)
- **PCR = 1**: Neutral market

## Example Output | उदाहरण आउटपुट

```
============================================================
MARKET SUMMARY
============================================================
Symbol: NIFTY
Spot Price: ₹23,500
PCR (Put-Call Ratio): 1.15
Total Call OI: 45,23,450
Total Put OI: 52,11,968
Timestamp: 05-Nov-2025 15:30:00
Available Expiries: 12
============================================================
```

## Disclaimer | अस्वीकरण

This tool is for educational purposes only. Trading in derivatives involves substantial risk. Always verify data from official sources before making trading decisions.

यह टूल केवल शैक्षिक उद्देश्यों के लिए है। डेरिवेटिव में ट्रेडिंग में पर्याप्त जोखिम शामिल है। ट्रेडिंग निर्णय लेने से पहले हमेशा आधिकारिक स्रोतों से डेटा सत्यापित करें।

## Support | सहायता

For issues or improvements, contact the developer.
