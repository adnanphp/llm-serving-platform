import asyncio
import aiohttp
import time
import statistics
import json
import random

class LoadTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.results = []
    
    async def send_request(self, session, prompt):
        start = time.time()
        try:
            async with session.post(
                f"{self.base_url}/generate",
                json={"prompt": prompt, "max_tokens": 30},
                timeout=30
            ) as response:
                data = await response.json()
                latency = (time.time() - start) * 1000
                return {
                    "success": True,
                    "latency_ms": latency,
                    "cached": data.get("cached", False),
                    "tokens_used": data.get("tokens_used", 0)
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "latency_ms": (time.time() - start) * 1000
            }
    
    async def run_test(self, prompts, concurrency, total):
        print(f"\n⚡ Test: {concurrency} concurrent, {total} requests")
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for i in range(total):
                prompt = random.choice(prompts)
                tasks.append(self.send_request(session, prompt))
                
                if len(tasks) >= concurrency:
                    batch = await asyncio.gather(*tasks)
                    self.results.extend(batch)
                    tasks = []
                    print(f"  Progress: {len(self.results)}/{total}", end="\r")
            
            if tasks:
                batch = await asyncio.gather(*tasks)
                self.results.extend(batch)
        
        self.analyze()
    
    def analyze(self):
        successful = [r for r in self.results if r["success"]]
        failed = [r for r in self.results if not r["success"]]
        cached = [r for r in successful if r.get("cached", False)]
        
        if successful:
            latencies = [r["latency_ms"] for r in successful]
            total_tokens = sum(r.get("tokens_used", 0) for r in successful)
            
            print(f"\n📊 Results:")
            print(f"  Total: {len(self.results)}")
            print(f"  Success: {len(successful)} ({len(successful)/len(self.results)*100:.1f}%)")
            print(f"  Failed: {len(failed)}")
            if len(successful) > 0:
                print(f"  Cached: {len(cached)} ({len(cached)/len(successful)*100:.1f}%)")
            print(f"\n  Latency (ms):")
            print(f"    Avg: {statistics.mean(latencies):.1f}")
            if len(latencies) >= 20:
                print(f"    P95: {statistics.quantiles(latencies, n=20)[18]:.1f}")
            print(f"    Max: {max(latencies):.1f}")
            print(f"  Total tokens: {total_tokens}")

async def main():
    prompts = [
        "What is machine learning?", 
        "Explain neural networks",
        "What is Python?", 
        "Tell me a joke", 
        "How does gravity work?",
        "What is cloud computing?", 
        "Explain Docker", 
        "What is AI?",
        "How does the internet work?", 
        "What is data science?"
    ] * 5
    
    tester = LoadTester()
    
    for concurrency in [1, 5, 10]:
        tester.results = []
        await tester.run_test(prompts, concurrency, 20)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
