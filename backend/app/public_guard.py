"""Bounded per-process request budget for optional public deployment.

Global limits deliberately avoid trusting client-provided forwarding headers.
This is not a distributed or per-user rate limiter.
"""
import asyncio
import time
from starlette.responses import JSONResponse

class PublicGuard:
    def __init__(self,app,rate=120,window=60,parallel=12,clock=time.monotonic):
        self.app=app
        self.rate=rate
        self.window=window
        self.parallel=parallel
        self.clock=clock
        self.start=clock()
        self.count=0
        self.active=0
        self.lock=asyncio.Lock()

    async def __call__(self,scope,receive,send):
        if scope["type"]!="http" or scope["path"]=="/health":
            return await self.app(scope,receive,send)
        path=scope["path"]
        if scope["method"] not in ("GET","HEAD") or path not in ("/api/v1/cities","/api/v1/forecast","/api/v1/map-weather","/api/v1/ai/status"):
            return await JSONResponse({"detail":"Not available in public mode"},status_code=404)(scope,receive,send)
        cost=9 if path.endswith("/map-weather") else 1
        async with self.lock:
            now=self.clock()
            if now-self.start>=self.window:
                self.start=now
                self.count=0
            allowed=self.count+cost<=self.rate and self.active<self.parallel
            if allowed:
                self.count+=cost
                self.active+=1
        if not allowed:
            return await JSONResponse({"detail":"Request budget exceeded"},status_code=429,headers={"Retry-After":str(self.window)})(scope,receive,send)
        try:
            await self.app(scope,receive,send)
        finally:
            async with self.lock:
                self.active-=1
