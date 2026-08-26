import redis
import json
import hashlib
import logging

logger = logging.getLogger(__name__)

class LLMCache:
    def __init__(self, host='localhost', port=6379, db=0, ttl=3600):
        self.ttl = ttl
        self.connected = False
        self.redis_client = None
        
        try:
            self.redis_client = redis.Redis(
                host=host, 
                port=port, 
                db=0, 
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2
            )
            self.redis_client.ping()
            self.connected = True
            logger.info(f"✅ Redis connected on {host}:{port}")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available on {host}:{port} - {e}")
            self.connected = False
    
    def _get_cache_key(self, prompt, **params):
        key_dict = {'prompt': prompt}
        key_dict.update(params)
        key_string = json.dumps(key_dict, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, prompt, **params):
        if not self.connected:
            return None
        try:
            cache_key = self._get_cache_key(prompt, **params)
            cached = self.redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.debug(f"Cache get error: {e}")
        return None
    
    def set(self, prompt, response, **params):
        if not self.connected:
            return
        try:
            cache_key = self._get_cache_key(prompt, **params)
            self.redis_client.setex(cache_key, self.ttl, json.dumps(response))
        except Exception as e:
            logger.debug(f"Cache set error: {e}")
