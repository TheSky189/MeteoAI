"""Optional Redis cache: failures degrade to uncached requests."""
import json
import os
import hashlib

def key_for(params):
    return "meteoai:forecast:v1:"+hashlib.sha256(json.dumps(params,sort_keys=True).encode()).hexdigest()

async def cached(key):
    url=os.getenv("REDIS_URL")
    if not url:
        return None
    try:
        from redis.asyncio import Redis
        async with Redis.from_url(url,socket_connect_timeout=1,socket_timeout=1) as client:
            value=await client.get(key)
            return json.loads(value) if value else None
    except Exception:
        return None

async def put(key,value,ttl=600):
    url=os.getenv("REDIS_URL")
    if not url:
        return
    try:
        from redis.asyncio import Redis
        async with Redis.from_url(url,socket_connect_timeout=1,socket_timeout=1) as client:
            await client.set(key,json.dumps(value),ex=ttl)
    except Exception:
        pass
