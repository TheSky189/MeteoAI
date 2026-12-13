"use client";
import {useEffect,useState} from "react";
type Observation={station:string;count:number;start:string;end:string;missing_within_span:number};
type Forecast={station:string;count:number;latest_capture:string;first_valid_day:string;last_valid_day:string};
type Task={task:string;ok:boolean;started_at:string;finished_at:string;error?:string};
type Report={available:boolean;observations:Observation[];forecasts:Forecast[];shadow_predictions:number;collector:null|{ok:boolean;started_at:string;finished_at:string;next_scheduled_at?:string;tasks:Task[]};backups:{name:string;bytes:number}[];checked_at:string};
const time=(s?:string)=>s?new Date(s).toLocaleString():"—";
export default function Monitor(){
 const [report,setReport]=useState<Report|null>(null),[error,setError]=useState(false),[refresh,setRefresh]=useState(0);
 useEffect(()=>{const controller=new AbortController();let busy=false;
 async function load(){if(busy)return;busy=true;try{const r=await fetch("/weather-api/monitor",{cache:"no-store",signal:controller.signal});if(!r.ok)throw Error();const v=await r.json();if(!controller.signal.aborted){setReport(v);setError(false)}}catch{if(!controller.signal.aborted)setError(true)}finally{busy=false}}
 void load();const timer=setInterval(load,30000);return()=>{controller.abort();clearInterval(timer)}},[refresh]);
 const total=(a:{count:number}[])=>a.reduce((n,r)=>n+r.count,0);
 return <main className="shell monitor"><header className="top"><div><p className="eyebrow">METEOAI / LOCAL OPERATIONS</p><h1>Collector monitor</h1><p className="muted">Real SQLite archive statistics · Local administration · Refreshes every 30 seconds</p></div><a href="/">Weather dashboard</a><button onClick={()=>setRefresh(n=>n+1)}>Refresh</button></header>
 {error&&<p role="alert" className="panel">Monitoring unavailable. Check the local backend and data profile. Any displayed report is the last successful response.</p>}
 {!report&&!error&&<p role="status">Loading collector statistics…</p>}
 {report&&<>{!report.available&&<p className="panel">No local archive yet. Start the data profile and allow a collection cycle to complete.</p>}
 <div className="monitor-metrics section">{[["AEMET observations",total(report.observations)],["Forecast snapshots",total(report.forecasts)],["Shadow predictions",report.shadow_predictions],["Daily backups",report.backups.length]].map(([label,n])=><article className="panel" key={label}><p className="muted">{label}</p><strong>{report.available?Number(n).toLocaleString():"—"}</strong></article>)}</div>
 <section className="section panel"><h2>Observation coverage</h2>{report.observations.length===0?<p className="muted">No observations recorded.</p>:report.observations.map(r=><article className="monitor-record" key={r.station}><strong>{r.station} · {r.count.toLocaleString()} days</strong><p>{r.start} — {r.end}</p><p className="muted">{r.missing_within_span} missing days within recorded span</p></article>)}</section>
 <section className="section panel"><h2>Archived forecasts</h2>{report.forecasts.map(r=><article className="monitor-record" key={r.station}><strong>{r.station} · {r.count.toLocaleString()} snapshots</strong><p>{r.first_valid_day} — {r.last_valid_day}</p><p className="muted">Last capture: {time(r.latest_capture)}</p></article>)}</section>
 <section className="section panel"><h2>Last completed collection cycle</h2>{report.collector?<><p role="status" className={report.collector.ok?"monitor-ok":"monitor-warn"}>{report.collector.ok?"All scheduled tasks succeeded":"One or more tasks failed"}</p><p className="muted">Finished: {time(report.collector.finished_at)} · Planned next cycle: {time(report.collector.next_scheduled_at)}</p><p className="muted">Schedule is an estimate, not a worker heartbeat.</p>{report.collector.tasks.map(t=><div className="monitor-task" key={t.task}><span>{t.task}</span><span className={t.ok?"monitor-ok":"monitor-warn"}>{t.ok?"OK":t.error||"Failed"}</span></div>)}</>:<p className="muted">No completed cycle recorded.</p>}</section>
 <section className="section panel"><h2>SQLite backups</h2>{report.backups.length===0?<p className="muted">No daily backup recorded.</p>:report.backups.map(b=><div className="monitor-task" key={b.name}><span>{b.name}</span><span>{(b.bytes/1024/1024).toFixed(2)} MiB</span></div>)}<p className="muted">Local volume only; keep separate off-host copies.</p></section><footer>Statistics checked: {time(report.checked_at)} · Counts are actual archived rows, not projected data.</footer></>}</main>
}
