"""
Simple AI Paper Trading Bot - WORKING VERSION
Uses direct HTTP requests to Ollama
"""

import requests
import json
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"

def test_ollama():
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": "llama3.2:3b", "prompt": "Say OK", "stream": False},
            timeout=30
        )
        return response.status_code == 200
    except:
        return False

def analyze_market(metrics):
    prompt = f"""Expert options trader analyzing NSE NIFTY:
Spot: ₹{metrics['spot']}, PCR: {metrics['pcr']}
Call OI Δ: {metrics['call_change']:,}, Put OI Δ: {metrics['put_change']:,}

ONE WORD: BULLISH, BEARISH or NEUTRAL?"""
    
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": "llama3.2:3b", "prompt": prompt, "stream": False},
            timeout=60
        )
        if response.status_code == 200:
            signal = response.json().get('response', 'NEUTRAL').strip().upper().split()[0]
            return signal if signal in ['BULLISH', 'BEARISH', 'NEUTRAL'] else 'NEUTRAL'
    except:
        pass
    return 'NEUTRAL'

if __name__ == "__main__":
    print("Testing Ollama...")
    if test_ollama():
        print("✅ Connected!")
        sample = {'spot': 24350, 'pcr': 1.15, 'call_change': -2345600, 'put_change': 3456700}
        print(f"\nAI Signal: {analyze_market(sample)}")
    else:
        print("❌ Run: ollama serve")
