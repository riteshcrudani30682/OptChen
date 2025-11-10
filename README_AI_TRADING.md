# 🤖 AI-Powered Paper Trading System

## Complete Setup Guide

### Step 1: Install Ollama (Local LLM)

**Windows:**
1. Download from: https://ollama.ai/download
2. Install the application
3. Open Command Prompt and run:
```bash
ollama pull llama3.2:3b
```

**Alternative Models (Optional):**
```bash
ollama pull phi3:mini        # Faster, 2GB
ollama pull mistral:7b       # Better analysis, 4GB
ollama pull llama3.1:8b      # Best, 5GB
```

### Step 2: Install Python Dependencies

```bash
cd D:\NSE_OptionChain
pip install -r requirements.txt
pip install ollama
```

### Step 3: Run the Bot

```bash
python ai_paper_trading.py
```

---

## How It Works

### 🔄 System Flow:

1. **Data Collection** (Every 5 minutes)
   - Fetches live NSE option chain data
   - Extracts PCR, OI changes, spot price

2. **AI Analysis**
   - Sends data to local LLM (Ollama)
   - Gets trading signal with reasoning
   - Sentiment analysis (Bullish/Bearish/Neutral)

3. **Paper Trading**
   - Executes virtual trades based on AI signals
   - Tracks P&L and performance
   - Learns from outcomes

4. **Database Storage**
   - SQLite database stores all data
   - Historical context for better decisions
   - Learning logs for improvement

---

## Features

✅ **Local AI** - No API costs, runs on your PC
✅ **Paper Trading** - Practice without risk
✅ **Learning System** - Bot improves over time
✅ **Real-time Analysis** - Live NSE data
✅ **Performance Tracking** - Win rate, P&L stats
✅ **Database Storage** - All trades logged

---

## AI Models Comparison

| Model | Size | RAM | Speed | Accuracy |
|-------|------|-----|-------|----------|
| **llama3.2:3b** | 2GB | 4GB | ⚡⚡⚡ | ⭐⭐⭐ |
| **phi3:mini** | 2GB | 4GB | ⚡⚡⚡ | ⭐⭐⭐ |
| **mistral:7b** | 4GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐ |
| **llama3.1:8b** | 5GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐⭐ |

---

## Output Example

```
================================================================================
                        🤖 AI PAPER TRADING BOT
================================================================================

📊 MARKET DATA - NIFTY
--------------------------------------------------------------------------------
⏰ Time: 2025-11-05 14:30:00
💹 Spot Price: ₹24,350.75
📈 PCR (OI): 1.15  |  PCR (Vol): 1.08
📞 Call OI Change: -2,345,600
📗 Put OI Change: +3,456,700

🤖 AI ANALYSIS
--------------------------------------------------------------------------------
Sentiment: BULLISH
Signal: BUY CALL
Risk Level: MEDIUM
Reasoning: Strong put writing visible with PCR above 1.1. Call OI reducing 
while Put OI increasing suggests bullish bias. Max pain at 24400 indicates 
upside potential.

📈 PERFORMANCE STATS
--------------------------------------------------------------------------------
Total Trades: 15
Win Rate: 66.67%
Total P&L: ₹12,450.00
Avg P&L per Trade: ₹830.00

💼 PORTFOLIO
--------------------------------------------------------------------------------
Capital: ₹112,450.00
Position: BUY CALL
Entry: ₹24,320.50
================================================================================

[Analysis running every 5 minutes. Press Ctrl+C to stop]
```

---

## Database Files

After running, you'll have:
- `trading_history.db` - SQLite database with all data
- `NIFTY_live_data.csv` - Historical market data

---

## Tips for Best Results

1. **Run during market hours** (9:15 AM - 3:30 PM)
2. **Start with 5-minute intervals**
3. **Let it run for at least 1 week** to learn patterns
4. **Review AI reasoning** to understand decisions
5. **Analyze performance stats** regularly

---

## Future Enhancements

- Real OpenAlgo integration for live trading
- Multi-timeframe analysis
- Advanced risk management
- Telegram/WhatsApp alerts
- Backtesting on historical data
- Strategy optimization
- Deep reinforcement learning

---

## Troubleshooting

**Problem:** Ollama not found
**Solution:** Install from https://ollama.ai/download

**Problem:** Model download fails
**Solution:** Check internet connection, try: `ollama pull llama3.2:3b`

**Problem:** NSE data fetch fails
**Solution:** Wait 30 seconds, NSE has rate limits

**Problem:** SQLite error
**Solution:** Delete `trading_history.db` and restart

---

## System Requirements

- **RAM:** Minimum 4GB (8GB recommended)
- **Storage:** 5GB free space
- **Internet:** Active connection for NSE data
- **OS:** Windows 10/11, macOS, Linux

---

## Disclaimer

⚠️ This is a **PAPER TRADING** bot for learning purposes only.
Do NOT use for live trading without thorough testing and risk management.
Past performance does not guarantee future results.
