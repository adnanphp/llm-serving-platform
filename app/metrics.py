from prometheus_client import Counter, Histogram, Gauge, generate_latest, REGISTRY
from fastapi import Response
import time

REQUEST_COUNT = Counter('llm_requests_total', 'Total LLM requests', ['model', 'endpoint'])
TOKEN_COUNT = Counter('llm_tokens_generated', 'Total tokens generated', ['model'])
LATENCY = Histogram('llm_latency_seconds', 'Response latency', buckets=[0.1, 0.5, 1.0, 2.0, 5.0])
ACTIVE_REQUESTS = Gauge('llm_active_requests', 'Active requests')
CACHE_HITS = Counter('llm_cache_hits_total', 'Cache hits', ['model'])

def track_latency(func):
    async def wrapper(*args, **kwargs):
        start = time.time()
        ACTIVE_REQUESTS.inc()
        try:
            result = await func(*args, **kwargs)
            LATENCY.observe(time.time() - start)
            return result
        finally:
            ACTIVE_REQUESTS.dec()
    return wrapper
