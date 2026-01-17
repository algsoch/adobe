"""
Test Gemini API Key and List Available Models
"""
import os
import asyncio
import aiohttp
from pathlib import Path
from dotenv import load_dotenv

# Load .env
load_dotenv(Path(__file__).parent.parent / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


async def test_gemini_api():
    """Test Gemini API key and list available models"""
    
    if not GEMINI_API_KEY:
        print("❌ GEMINI_API_KEY not found in .env file")
        return
    
    print(f"🔑 Testing API Key: {GEMINI_API_KEY[:20]}...")
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: List available models
        print("\n📋 Fetching available Gemini models...\n")
        
        url = f"{GEMINI_BASE_URL}/models?key={GEMINI_API_KEY}"
        
        try:
            async with session.get(url) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = data.get("models", [])
                    
                    print(f"✅ API Key is VALID! Found {len(models)} models:\n")
                    print("-" * 80)
                    
                    for model in models:
                        name = model.get("name", "").replace("models/", "")
                        display_name = model.get("displayName", "")
                        description = model.get("description", "")
                        supported = model.get("supportedGenerationMethods", [])
                        
                        print(f"📦 Model: {name}")
                        print(f"   Display Name: {display_name}")
                        print(f"   Description: {description[:100]}...")
                        print(f"   Methods: {', '.join(supported)}")
                        print()
                    
                    print("-" * 80)
                    print("\n💡 Recommended models for your use case:")
                    print("   • gemini-1.5-flash (Fast, cost-effective)")
                    print("   • gemini-1.5-pro (Advanced reasoning)")
                    print("   • gemini-2.0-flash-exp (Latest experimental)")
                    
                    print("\n📝 Update your .env file:")
                    print("   GEMINI_MODEL=gemini-1.5-flash")
                    
                elif resp.status == 400:
                    error = await resp.json()
                    print(f"❌ API Key Error: {error}")
                    print("   Your API key may be invalid or expired")
                    
                elif resp.status == 403:
                    print("❌ Access Forbidden")
                    print("   Your API key doesn't have permission to access this endpoint")
                    
                else:
                    print(f"❌ Unexpected error: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text[:200]}")
        
        except Exception as e:
            print(f"❌ Connection Error: {e}")
            print("   Check your internet connection")
        
        
        # Test 2: Try a simple generation
        print("\n\n🧪 Testing text generation...\n")
        
        test_model = "gemini-1.5-flash"
        gen_url = f"{GEMINI_BASE_URL}/models/{test_model}:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "contents": [{
                "parts": [{
                    "text": "Say 'API test successful' if you can read this."
                }]
            }]
        }
        
        try:
            async with session.post(gen_url, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"✅ Generation Test: SUCCESS")
                    print(f"   Response: {text}")
                else:
                    error_text = await resp.text()
                    print(f"❌ Generation failed: {resp.status}")
                    print(f"   Error: {error_text[:200]}")
        
        except Exception as e:
            print(f"❌ Generation test failed: {e}")


if __name__ == "__main__":
    asyncio.run(test_gemini_api())
