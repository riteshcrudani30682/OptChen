"""
Quick test to verify Ollama connection
"""
import ollama
import sys

print("Testing Ollama connection...")

try:
    # Test 1: List models
    print("\n1. Checking installed models...")
    models = ollama.list()
    print(f"✅ Found {len(models.get('models', []))} models")
    for model in models.get('models', []):
        print(f"   - {model['name']}")
    
    # Test 2: Simple chat
    print("\n2. Testing chat functionality...")
    response = ollama.chat(
        model='llama3.2:3b',
        messages=[{'role': 'user', 'content': 'Say hello in one word'}]
    )
    print(f"✅ Model response: {response['message']['content']}")
    
    print("\n✅ All tests passed! Ollama is working correctly.")
    print("You can now run: python ai_paper_trading.py")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTroubleshooting steps:")
    print("1. Start Ollama server: ollama serve")
    print("2. Check if model exists: ollama list")
    print("3. Download model if needed: ollama pull llama3.2:3b")
    sys.exit(1)
