# test_final.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

def test_specific_model():
    if not API_KEY:
        print("❌ No API key found in .env file")
        return
    
    print(f"🔑 Testing API key: {API_KEY[:10]}...")
    
    # Test with gemini-2.0-flash which is in your available models
    model = "gemini-2.0-flash"
    version = "v1beta"
    
    url = f"https://generativelanguage.googleapis.com/{version}/models/{model}:generateContent?key={API_KEY}"
    
    data = {
        "contents": [{
            "parts": [{"text": "Hello! Say 'SUCCESS' if this works."}]
        }]
    }
    
    try:
        print(f"🔍 Testing: {version}/{model}")
        response = requests.post(url, json=data, timeout=10)
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            reply = result['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ SUCCESS! Response: {reply}")
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

if __name__ == "__main__":
    success = test_specific_model()
    if success:
        print("\n🎉 Model is working! You can now run the FastAPI app.")
    else:
        print("\n❌ Model test failed. Check your API key and permissions.")