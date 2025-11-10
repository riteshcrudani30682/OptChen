"""
Simple AI Paper Trading Bot - WORKING VERSION
Uses direct HTTP requests to Ollama (bypasses library issues)
"""

import requests
import json
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"

def test_ollama():
    """Test if Ollama is responding"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": "llama3.2:3b", "prompt": "Say OK", "stream": False},
            timeout=30
        )
        return response.status_code == 200
    except Exception as e:
        print(f"Connection error: {e}")
        return False

def analyze_market(metrics):
    """Get AI trading signal"""
    prompt = f"""You are an expert options trader analyzing NSE NIFTY:

Spot Price: ₹{metrics['spot']}
PCR (OI): {metrics['pcr']}
Call OI Change: {metrics['call_change']:,}
Put OI Change: {metrics['put_change']:,}

Give ONE WORD response only: BULLISH, BEARISH or NEUTRAL"""
    
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": "llama3.2:3b", "prompt": prompt, "stream": False},
            timeout=60
        )
        
        if response.status_code == 200:
            signal = response.json().get('response', 'NEUTRAL').strip().upper().split()[0]
            return signal if signal in ['BULLISH', 'BEARISH', 'NEUTRAL'] else 'NEUTRAL'
    except Exception as e:
        print(f"Analysis error: {e}")
    
    return 'NEUTRAL'

if __name__ == "__main__":
    print("=" * 60)
    print("🤖 AI TRADING BOT - TEST")
    print("=" * 60)
    
    print("\n1. Testing Ollama connection...")
    if test_ollama():
        print("✅ Ollama connected successfully!")
        
        print("\n2. Running AI analysis on sample data...")
        sample = {
            'spot': 24350.75,
            'pcr': 1.15,
            'call_change': -2345600,
            'put_change': 3456700
        }
        
        print(f"\nMarket Data:")
        print(f"  Spot: ₹{sample['spot']}")
        print(f"  PCR: {sample['pcr']}")
        print(f"  Call OI Δ: {sample['call_change']:,}")
        print(f"  Put OI Δ: {sample['put_change']:,}")
        
        print("\n🤖 Getting AI signal...")
        signal = analyze_market(sample)
        
        print(f"\n✅ AI Signal: {signal}")
        print("\n" + "=" * 60)
        print("✅ Test PASSED! Ollama is working correctly.")
        print("Now you can run the full bot.")
    else:
        print("❌ Ollama not responding!")
        print("\nMake sure Ollama server is running:")
        print("  ollama serve")