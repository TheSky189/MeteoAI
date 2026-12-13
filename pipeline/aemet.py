"""Bounded AEMET ingestion; never include credential-bearing URLs in errors."""
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
import httpx
from .observations import normalize

BASE = "https://opendata.aemet.es/opendata/api"

class AemetError(RuntimeError):
    def __init__(self,stage,reason,status=None):
        self.stage,self.reason,self.status=stage,reason,status
        super().__init__(f"AEMET {stage}: {reason}"+(f" (HTTP/API {status})" if status is not None else ""))

class RequestPolicy:
    def __init__(self,interval=1.2,attempts=4,max_delay=120,sleep=time.sleep,clock=time.monotonic):
        self.interval,self.attempts,self.max_delay=interval,attempts,max_delay
        self.sleep,self.clock=sleep,clock
        self.last=None
    def pace(self):
        if self.last is not None:
            self.sleep(max(0,self.interval-(self.clock()-self.last)))
        self.last=self.clock()
    def delay(self,attempt,header):
        wait=min(self.max_delay,2**attempt*2)
        if header:
            try: value=float(header)
            except ValueError:
                try:value=(parsedate_to_datetime(header)-datetime.now(timezone.utc)).total_seconds()
                except (ValueError,TypeError,OverflowError):value=0
            if value>self.max_delay:
                raise AemetError("retry","Retry-After exceeds cycle wait budget",429)
            wait=max(wait,value)
        self.sleep(wait)

def ranges(start,end):
    if start>end:raise ValueError("Start after end")
    while start<=end:
        stop=min(end,start+timedelta(days=27))
        yield start,stop
        start=stop+timedelta(days=1)

def request_json(client,url,stage,policy,params=None):
    for attempt in range(policy.attempts):
        policy.pace()
        retry_after=None
        try:
            kwargs={"follow_redirects":False}
            if params is not None:kwargs["params"]=params
            response=client.get(url,**kwargs)
            status=response.status_code
            if status==404:return None
            if status in (408,429) or 500<=status<=599:
                error=AemetError(stage,"transient upstream failure",status)
                retry_after=response.headers.get("Retry-After")
            elif not 200<=status<300:
                raise AemetError(stage,"request rejected",status)
            else:
                try:payload=response.json()
                except (ValueError,UnicodeError):raise AemetError(stage,"invalid JSON") from None
                if stage=="metadata":
                    if not isinstance(payload,dict):raise AemetError(stage,"invalid metadata")
                    code=str(payload.get("estado","200"))
                    if code=="404":return None
                    if code in ("408","429") or (code.isdigit() and 500<=int(code)<=599):
                        error=AemetError(stage,"transient API failure",int(code))
                        retry_after=response.headers.get("Retry-After")
                    elif code!="200":raise AemetError(stage,"API rejected request",int(code) if code.isdigit() else None)
                    else:return payload
                else:return payload
        except httpx.TransportError:
            error=AemetError(stage,"network or timeout failure")
        if attempt+1==policy.attempts:raise error from None
        print(f"{error}; retry {attempt+1}/{policy.attempts-1}",flush=True)
        policy.delay(attempt,retry_after)
    raise AemetError(stage,"retry exhausted")

def fetch(client,station,start,end,key,policy=None):
    if not station.isalnum():raise ValueError("Invalid station")
    policy=policy or RequestPolicy()
    url=f"{BASE}/valores/climatologicos/diarios/datos/fechaini/{start}T00:00:00UTC/fechafin/{end}T23:59:59UTC/estacion/{station}"
    meta=request_json(client,url,"metadata",policy,{"api_key":key})
    if meta is None:return []
    try:
        target=urlparse(meta["datos"])
        if target.scheme!="https" or target.hostname!="opendata.aemet.es" or target.username or target.password or target.port not in (None,443):
            raise ValueError()
    except (ValueError,KeyError,TypeError,AttributeError):raise AemetError("metadata","unexpected data URL") from None
    rows=request_json(client,target.geturl(),"data",policy)
    if rows is None:return []
    try:
        if not isinstance(rows,list):raise ValueError()
        normalized=[normalize(row) for row in rows]
        if any(r["station"]!=station or not start.isoformat()<=r["day"]<=end.isoformat() for r in normalized):raise ValueError()
        return normalized
    except (ValueError,KeyError,TypeError,AttributeError):raise AemetError("data","observation validation failed") from None
