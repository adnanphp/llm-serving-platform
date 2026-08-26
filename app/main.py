from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import generate_latest
import requests
import time
import json
import logging

from models import GenerateRequest, GenerateResponse
from cache import LLMCache
from metrics import REQUEST_COUNT, TOKEN_COUNT, CACHE_HITS

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="LLM Serving Platform (CPU Edition)")

# Configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "tinyllama"

# Initialize cache - try Redis on different ports
cache = LLMCache(host='localhost', port=6380)  # Try 6380 first
if not cache.connected:
    cache = LLMCache(host='localhost', port=6379)  # Fallback to 6379

# ============ ROOT ENDPOINTS ============
@app.get("/")
async def root():
    return {
        "service": "LLM Serving Platform",
        "status": "running",
        "backend": "Ollama",
        "model": MODEL_NAME,
        "cache": "enabled" if cache.connected else "disabled"
    }

@app.get("/health")
async def health():
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=2)
        ollama_status = "healthy" if resp.status_code == 200 else "unhealthy"
    except:
        ollama_status = "unreachable"
    
    return {
        "status": "healthy",
        "backend": "ollama",
        "ollama": ollama_status,
        "model": MODEL_NAME,
        "cache": "enabled" if cache.connected else "disabled"
    }

@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain")

# ============ SINGLE GENERATE ============
@app.post("/generate")
async def generate_endpoint(request: GenerateRequest):
    """Generate text using Ollama"""
    
    REQUEST_COUNT.labels(model=MODEL_NAME, endpoint='/generate').inc()
    logger.info(f"📝 Generating: {request.prompt[:30]}...")
    
    # Check cache
    cached = cache.get(
        request.prompt,
        temperature=request.temperature,
        max_tokens=request.max_tokens
    )
    
    if cached:
        CACHE_HITS.labels(model=MODEL_NAME).inc()
        logger.info(f"✅ Cache HIT!")
        return GenerateResponse(
            response=cached["response"],
            cached=True,
            time_ms=0,
            tokens_used=cached.get("tokens_used", 0),
            model=MODEL_NAME
        )
    
    # Call Ollama
    start = time.time()
    
    try:
        payload = {
            "model": MODEL_NAME,
            "prompt": request.prompt,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens
            }
        }
        
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Ollama error: {response.text}")
        
        result = response.json()
        response_text = result.get("response", "")
        tokens_used = result.get("eval_count", 0)
        
        elapsed = (time.time() - start) * 1000
        
        # Cache
        cache.set(
            request.prompt,
            {"response": response_text, "tokens_used": tokens_used},
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        TOKEN_COUNT.labels(model=MODEL_NAME).inc(tokens_used)
        
        logger.info(f"✅ Generated {tokens_used} tokens in {elapsed:.2f}ms")
        
        return GenerateResponse(
            response=response_text,
            cached=False,
            time_ms=elapsed,
            tokens_used=tokens_used,
            model=MODEL_NAME
        )
        
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Ollama service not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ BATCH GENERATE ============
@app.post("/generate_batch")
async def generate_batch_endpoint(requests_list: list[GenerateRequest]):
    """Batch generation"""
    logger.info(f"📦 Batch: {len(requests_list)} requests")
    
    results = []
    start = time.time()
    
    for req in requests_list:
        try:
            resp = await generate_endpoint(req)
            results.append({
                "success": True,
                "prompt": req.prompt[:50] + "...",
                "response": resp.response[:100] + "...",
                "time_ms": resp.time_ms,
                "cached": resp.cached,
                "tokens_used": resp.tokens_used
            })
        except Exception as e:
            results.append({
                "success": False,
                "prompt": req.prompt[:50] + "...",
                "error": str(e)
            })
    
    return {
        "batch_size": len(requests_list),
        "total_time_ms": (time.time() - start) * 1000,
        "results": results
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting LLM Serving Platform...")
    print(f"📦 Model: {MODEL_NAME}")
    print(f"💾 Cache: {'Enabled' if cache.connected else 'Disabled'}")
    print("🌐 Server running at: http://localhost:8000")
    print("📊 Metrics at: http://localhost:8000/metrics")
    print("📝 Docs at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
