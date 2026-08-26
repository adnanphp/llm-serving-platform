import requests
import time
import json

BASE_URL = "http://localhost:8000"

def test_health():
    print("\n=== Health Check ===")
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        print(json.dumps(r.json(), indent=2))
    except Exception as e:
        print(f"❌ Error: {e}")

def test_generate():
    print("\n=== Generate Test ===")
    
    prompts = [
        "What is machine learning?",
        "Tell me a short joke",
        "Explain the water cycle"
    ]
    
    for prompt in prompts:
        start = time.time()
        try:
            r = requests.post(
                f"{BASE_URL}/generate",
                json={"prompt": prompt, "max_tokens": 30},
                timeout=30
            )
            
            if r.status_code == 200:
                data = r.json()
                print(f"\n📝 Prompt: {prompt}")
                print(f"📄 Response: {data['response'][:80]}...")
                print(f"⏱️  Time: {data['time_ms']:.2f}ms")
                print(f"💾 Cached: {data['cached']}")
                print(f"🔢 Tokens: {data['tokens_used']}")
            else:
                print(f"❌ Error {r.status_code}: {r.text[:200]}")
        except Exception as e:
            print(f"❌ Exception: {e}")

def test_cache():
    print("\n=== Cache Test ===")
    prompt = "What is artificial intelligence?"
    
    try:
        print("🔄 First request (should be uncached)...")
        r1 = requests.post(f"{BASE_URL}/generate", json={"prompt": prompt})
        
        print("🔄 Second request (should be cached)...")
        r2 = requests.post(f"{BASE_URL}/generate", json={"prompt": prompt})
        
        if r1.status_code == 200 and r2.status_code == 200:
            data1 = r1.json()
            data2 = r2.json()
            print(f"Request 1 - Cached: {data1['cached']}, Time: {data1['time_ms']:.2f}ms")
            print(f"Request 2 - Cached: {data2['cached']}, Time: {data2['time_ms']:.2f}ms")
            if data2['cached']:
                print("✅ Cache is WORKING!")
            else:
                print("⚠️  Cache not working - make sure Redis is running")
        else:
            print(f"❌ Test failed: {r1.status_code}, {r2.status_code}")
    except Exception as e:
        print(f"❌ Exception: {e}")

def test_batch():
    print("\n=== Batch Test ===")
    prompts = [
        {"prompt": "What is Python?"},
        {"prompt": "Explain Docker"},
        {"prompt": "What is Kubernetes?"}
    ]
    
    try:
        r = requests.post(f"{BASE_URL}/generate_batch", json=prompts, timeout=60)
        if r.status_code == 200:
            data = r.json()
            print(f"✅ Batch complete: {data['batch_size']} requests")
            print(f"⏱️  Total time: {data['total_time_ms']:.2f}ms")
            for result in data['results']:
                status = "✅" if result['success'] else "❌"
                print(f"{status} {result['prompt']} - Cached: {result.get('cached', False)}")
        else:
            print(f"❌ Batch failed: {r.text[:200]}")
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    print("🧪 Testing LLM Serving Platform...")
    print("=" * 50)
    test_health()
    test_generate()
    test_cache()
    test_batch()
    print("\n" + "=" * 50)
    print("✅ Tests complete!")
