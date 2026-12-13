from datetime import date
import httpx
import pytest
from pipeline.aemet import fetch,RequestPolicy,AemetError
from pipeline.__main__ import planned_batches
from pipeline.store import connect,save
from pipeline.observations import normalize

def test_retry_and_no_secret(capsys):
    responses=iter([(429,{},{"Retry-After":"3"}),(200,{"estado":200,"datos":"https://opendata.aemet.es/data"},{}),(200,[{"fecha":"2026-01-01","indicativo":"0200E"}],{})])
    def respond(req):
        status,body,headers=next(responses)
        if req.url.path=="/data":assert "api_key" not in req.url.params
        return httpx.Response(status,json=body,headers=headers)
    delays=[]
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        rows=fetch(client,"0200E",date(2026,1,1),date(2026,1,1),"SECRET",RequestPolicy(sleep=delays.append))
    assert len(rows)==1 and 3 in delays
    assert "SECRET" not in capsys.readouterr().out

def test_auth_failure_does_not_retry():
    calls=[]
    def respond(req):
        calls.append(req)
        return httpx.Response(401)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(AemetError,match="401") as exc:
            fetch(client,"0200E",date(2026,1,1),date(2026,1,1),"SECRET")
    assert len(calls)==1 and "SECRET" not in str(exc.value)

def test_old_gap_and_recent_refresh(tmp_path):
    with connect(tmp_path/"data.db") as conn:
        save(conn,[normalize({"fecha":"2026-01-01","indicativo":"0200E"}),normalize({"fecha":"2026-01-03","indicativo":"0200E"})])
        plan=planned_batches(conn,"0200E",date(2026,1,1),date(2026,1,10),2)
        assert plan==[(date(2026,1,4),date(2026,1,10)),(date(2026,1,2),date(2026,1,2))]
