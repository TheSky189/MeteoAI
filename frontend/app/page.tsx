"use client";
import {useEffect,useState} from "react";
type City={id?:number;name:string;latitude:number;longitude:number;country?:string};
type Series={time:string[];[key:string]:(string|number|null)[]};
type Forecast={source:string;retrieved_at:string;data:{timezone:string;current?:Record<string,number|string|null>;daily:Series;hourly?:Series}};
const initial={name:"Barcelona",latitude:41.3874,longitude:2.1686};
function weather(code:unknown):[string,string]{
 const n=typeof code==="number"?code:-1;
 if(n===0)return ["☀","Despejado"];if(n>=1&&n<=3)return ["⛅","Nubes"];if(n===45||n===48)return ["🌫","Niebla"];if(n>=95)return ["⛈","Tormenta"];if(n>=71&&n<=77||n===85||n===86)return ["❄","Nieve"];if(n>=51&&n<=82)return ["🌧","Lluvia"];return ["—","Sin datos"];
}
const fmt=(v:unknown,unit="")=>typeof v==="number"&&Number.isFinite(v)?Math.round(v*10)/10+unit:"—";
const dayLabel=(s:string)=>new Intl.DateTimeFormat("es-ES",{weekday:"short",day:"numeric",month:"short",timeZone:"UTC"}).format(new Date(s+"T12:00:00Z"));
export default function Home(){
 const [city,setCity]=useState<City>(initial),[query,setQuery]=useState(""),[cities,setCities]=useState<City[]>([]),[forecast,setForecast]=useState<Forecast|null>(null),[error,setError]=useState(""),[searchError,setSearchError]=useState(""),[days,setDays]=useState(7),[refresh,setRefresh]=useState(0),[ai,setAi]=useState<boolean|null>(null);
 useEffect(()=>{const c=new AbortController();setForecast(null);setError("");fetch("/weather-api/forecast?latitude="+city.latitude+"&longitude="+city.longitude+"&days="+days,{signal:c.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(!c.signal.aborted)setForecast(v)}).catch(()=>{if(!c.signal.aborted)setError("No se pudo obtener la predicción.")});return()=>c.abort()},[city,days,refresh]);
 useEffect(()=>{fetch("/weather-api/ai/status").then(r=>r.ok?r.json():Promise.reject()).then(v=>setAi(Boolean(v.configured))).catch(()=>setAi(null))},[]);
 async function search(e:React.FormEvent){e.preventDefault();setSearchError("");setCities([]);try{const r=await fetch("/weather-api/cities?q="+encodeURIComponent(query));if(!r.ok)throw Error();const v=await r.json();setCities(v.results);if(!v.results.length)setSearchError("No se encontraron ciudades.")}catch{setSearchError("No se pudo buscar la ciudad.")}}
 function locate(){if(!navigator.geolocation){setSearchError("Geolocalización no disponible.");return}navigator.geolocation.getCurrentPosition(p=>{setCity({name:"Mi ubicación",latitude:p.coords.latitude,longitude:p.coords.longitude});setSearchError("")},()=>setSearchError("No se pudo obtener tu ubicación."),{timeout:10000})}
 const c=forecast?.data.current,d=forecast?.data.daily,h=forecast?.data.hourly;
 const hours=h?.time.map((t,i)=>({t,i})).filter(v=>typeof c?.time!=="string"||v.t>=c.time).slice(0,24)??[];
 const [symbol,description]=weather(c?.weather_code);
 return <main className="shell">
 <header className="top"><div><p className="eyebrow">METEOAI / WEATHER LAB</p><h1>Tu tiempo, con datos.</h1><p className="muted">Predicción meteorológica y ciencia de datos.</p></div><span className="source">Open-Meteo · Predicción numérica</span></header>
 <form onSubmit={search} className="search"><input aria-label="Ciudad" required minLength={2} maxLength={100} value={query} onChange={e=>setQuery(e.target.value)} placeholder="Busca una ciudad…"/><button className="primary">Buscar</button><button type="button" onClick={locate}>Mi ubicación</button></form>
 {searchError&&<p role="alert">{searchError}</p>}
 <div className="city-results">{cities.map(v=><button key={v.id??v.name+v.latitude+v.longitude} onClick={()=>{setCity(v);setCities([])}}>{v.name} · {v.country}</button>)}</div>
 <section className="hero"><div className="hero-top"><div><p className="eyebrow">CONDICIONES ACTUALES</p><h2>{city.name}</h2></div><button onClick={()=>setRefresh(v=>v+1)}>Actualizar</button></div>
 {error?<p role="alert">{error}</p>:!forecast?<p role="status">Cargando datos…</p>:<><div className="reading"><span className="symbol" aria-hidden>{symbol}</span><div><strong>{fmt(c?.temperature_2m,"°")}</strong><p>{description} · Sensación {fmt(c?.apparent_temperature,"°")}</p></div></div><p className="muted">Consulta: {new Date(forecast.retrieved_at).toLocaleString("es-ES",{timeZone:forecast.data.timezone})} · {forecast.data.timezone}</p></>}
 </section>
 {forecast&&<><section className="metrics">{[["Humedad",fmt(c?.relative_humidity_2m,"%")],["Viento",fmt(c?.wind_speed_10m," km/h")],["UV máximo",fmt(d?.uv_index_max?.[0])],["Precipitación",fmt(d?.precipitation_sum?.[0]," mm")],["Amanecer",String(d?.sunrise?.[0]??"—").split("T").pop()],["Atardecer",String(d?.sunset?.[0]??"—").split("T").pop()]].map(([label,value])=><article className="panel" key={label}><p className="muted">{label}</p><strong>{value}</strong></article>)}</section>
 <section className="section"><h2>Próximas 24 horas</h2><div className="hourly">{hours.map(({t,i})=><article key={t} className="panel"><p>{t.slice(11,16)}</p><span aria-hidden>{weather(h?.weather_code?.[i])[0]}</span><strong>{fmt(h?.temperature_2m?.[i],"°")}</strong><small>💧 {fmt(h?.precipitation_probability?.[i],"%")}</small></article>)}</div></section>
 <section className="section"><div className="hero-top"><h2>Previsión diaria</h2><div className="toggle">{[7,14].map(n=><button key={n} aria-pressed={days===n} onClick={()=>setDays(n)}>{n} días</button>)}</div></div><div className="daily">{d?.time.map((t,i)=><article className="panel day" key={t}><p>{dayLabel(t)}</p><span aria-hidden>{weather(d.weather_code?.[i])[0]}</span><strong>{fmt(d.temperature_2m_max?.[i],"°")} / {fmt(d.temperature_2m_min?.[i],"°")}</strong><small>{fmt(d.precipitation_probability_max?.[i],"%")} lluvia · {fmt(d.precipitation_sum?.[i]," mm")}</small></article>)}</div></section></>}
 <section className="section panel"><p className="eyebrow">METEOAI LAB</p><h2>Predicción asistida por IA</h2><p>{ai===true?"Directorio de modelos configurado; la corrección todavía no se aplica a esta página.":ai===false?"Sin modelos configurados. Se muestra la predicción numérica original.":"Estado de modelos no disponible."}</p></section>
 <footer>Datos: <a href="https://open-meteo.com/">Open-Meteo</a> · No sustituye a los avisos oficiales de AEMET.</footer></main>
}
