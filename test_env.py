#!/usr/bin/env python3
"""
Test script to verify .env file loading works correctly
"""

import os
from dotenv import load_dotenv

print("🧪 Testing Environment Variable Loading")
print("=" * 50)

# Check if .env file exists
if os.path.exists('.env'):
    print("✅ .env file found")
    
    # Read and display .env content (safely)
    with open('.env', 'r') as f:
        content = f.read()
        lines = content.strip().split('\n')
        for line in lines:
            if line.startswith('OPENAI_API_KEY='):
                key_part = line.split('=', 1)[1]
                if key_part:
                    print(f"✅ .env contains API key: {key_part[:20]}...")
                else:
                    print("❌ .env has empty API key")
            else:
                print(f"✅ .env contains: {line}")
else:
    print("❌ .env file not found")
    print("💡 Create .env file with: echo 'OPENAI_API_KEY=your-key' > .env")

print("\n🔄 Loading environment variables...")

# Load environment variables
load_dotenv()

# Test environment loading
api_key = os.getenv('OPENAI_API_KEY')
model_name = os.getenv('MODEL_NAME')
temperature = os.getenv('TEMPERATURE')

print(f"📊 Environment Variables:")
print(f"  API Key: {'✅ Loaded (' + api_key[:20] + '...)' if api_key else '❌ Not found'}")
print(f"  Model: {'✅ ' + model_name if model_name else '❌ Not found'}")
print(f"  Temperature: {'✅ ' + temperature if temperature else '❌ Not found'}")

# Validate API key format
if api_key:
    if api_key.startswith('sk-proj-') or api_key.startswith('sk-'):
        print("✅ API key format looks correct")
    else:
        print("⚠️ API key format may be incorrect (should start with 'sk-proj-' or 'sk-')")
    
    if api_key in ['your-openai-api-key', 'your-actual-key-here', 'sk-proj-your-real-key-here']:
        print("❌ API key is still a placeholder - replace with real key")
    else:
        print("✅ API key appears to be real (not a placeholder)")

# Test OpenAI connection
print("\n🔗 Testing OpenAI Connection...")
try:
    from langchain_openai import ChatOpenAI
    
    if api_key and not api_key.startswith('your-'):
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.1,
            openai_api_key=api_key
        )
        
        # Test with a simple prompt
        test_response = llm.invoke("Say 'Hello from OpenAI!'")
        print(f"✅ OpenAI connection successful: {test_response.content}")
    else:
        print("⏭️ Skipping OpenAI test (invalid API key)")
        
except Exception as e:
    print(f"❌ OpenAI connection failed: {e}")

print("\n" + "=" * 50)
print("💡 Next steps:")
if not api_key:
    print("1. Create .env file with your API key")
    print("2. Format: OPENAI_API_KEY=sk-proj-your-actual-key")
elif api_key.startswith('your-'):
    print("1. Replace placeholder API key with real key from OpenAI")
    print("2. Get key from: https://platform.openai.com/api-keys")
else:
    print("1. Environment setup looks good!")
    print("2. Try running: python main.py")