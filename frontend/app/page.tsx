"use client";
import {useEffect,useState} from "react";
import dynamic from "next/dynamic";
import {translate,locales,type Lang} from "./i18n";
import WeatherChart from "./weather-chart";
import AIComparison from "./ai-comparison";
const WeatherMap=dynamic(()=>import("./weather-map"),{ssr:false});
type City={id?:number;name:string;latitude:number;longitude:number;country?:string};
type Series={time:string[];[key:string]:(string|number|null)[]};
type Forecast={source:string;retrieved_at:string;data:{timezone:string;current?:Record<string,number|string|null>;daily:Series;hourly?:Series}};
const initial={name:"Barcelona",latitude:41.3874,longitude:2.1686};
function weather(code:unknown):[string,number]{
 const n=typeof code==="number"?code:-1;
 if(n===0)return ["☀",33];if(n>=1&&n<=3)return ["⛅",34];if(n===45||n===48)return ["🌫",35];if(n>=95)return ["⛈",36];if(n>=71&&n<=77||n===85||n===86)return ["❄",37];if(n>=51&&n<=82)return ["🌧",38];return ["—",39];
}
const fmt=(v:unknown,unit="")=>typeof v==="number"&&Number.isFinite(v)?Math.round(v*10)/10+unit:"—";
const dayLabel=(s:string,lang:Lang)=>new Intl.DateTimeFormat(locales[lang],{weekday:"short",day:"numeric",month:"short",timeZone:"UTC"}).format(new Date(s+"T12:00:00Z"));
export default function Home(){
 const [city,setCity]=useState<City>(initial),[query,setQuery]=useState(""),[cities,setCities]=useState<City[]>([]),[forecast,setForecast]=useState<Forecast|null>(null),[error,setError]=useState(""),[searchError,setSearchError]=useState(""),[days,setDays]=useState(7),[refresh,setRefresh]=useState(0),[ai,setAi]=useState<boolean|null>(null);
 const [lang,setLang]=useState<Lang>("es"),[favorites,setFavorites]=useState<City[]>([]);
 const t=(key:number)=>translate(lang,key);
 useEffect(()=>{try{const l=localStorage.getItem("meteoai-lang");if(l&&["es","ca","en","zh"].includes(l))setLang(l as Lang);const raw=JSON.parse(localStorage.getItem("meteoai-favorites")||"[]");if(Array.isArray(raw))setFavorites(raw.filter((v:City)=>v&&typeof v.name==="string"&&Number.isFinite(v.latitude)&&Number.isFinite(v.longitude)&&Math.abs(v.latitude)<=90&&Math.abs(v.longitude)<=180).slice(0,20))}catch{}},[]);
 function language(l:Lang){setLang(l);try{localStorage.setItem("meteoai-lang",l)}catch{}}
 useEffect(()=>{document.documentElement.lang=lang},[lang]);
 const same=(a:City,b:City)=>Math.abs(a.latitude-b.latitude)<0.00001&&Math.abs(a.longitude-b.longitude)<0.00001;
 const saved=favorites.some(v=>same(v,city));
 function toggleFavorite(){const next=saved?favorites.filter(v=>!same(v,city)):[...favorites,city].slice(-20);setFavorites(next);try{localStorage.setItem("meteoai-favorites",JSON.stringify(next))}catch{}}
 useEffect(()=>{const c=new AbortController();setForecast(null);setError("");fetch("/weather-api/forecast?latitude="+city.latitude+"&longitude="+city.longitude+"&days="+days,{signal:c.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(!c.signal.aborted)setForecast(v)}).catch(()=>{if(!c.signal.aborted)setError(String(7))});return()=>c.abort()},[city,days,refresh]);
 useEffect(()=>{fetch("/weather-api/ai/status").then(r=>r.ok?r.json():Promise.reject()).then(v=>setAi(Boolean(v.configured))).catch(()=>setAi(null))},[]);
 async function search(e:React.FormEvent){e.preventDefault();setSearchError("");setCities([]);try{const r=await fetch("/weather-api/cities?q="+encodeURIComponent(query));if(!r.ok)throw Error();const v=await r.json();setCities(v.results);if(!v.results.length)setSearchError(String(8))}catch{setSearchError(String(9))}}
 function locate(){if(!navigator.geolocation){setSearchError(String(10));return}navigator.geolocation.getCurrentPosition(p=>{setCity({name:t(6),latitude:p.coords.latitude,longitude:p.coords.longitude});setSearchError("")},()=>setSearchError(String(11)),{timeout:10000})}
 const c=forecast?.data.current,d=forecast?.data.daily,h=forecast?.data.hourly;
 const hours=h?.time.map((t,i)=>({t,i})).filter(v=>typeof c?.time!=="string"||v.t>=c.time).slice(0,24)??[];
 const [symbol,description]=weather(c?.weather_code);
 return <main className="shell"><a className="skip-link" href="#forecast">{({es:"Saltar al pronóstico",ca:"Salta a la previsió",en:"Skip to forecast",zh:"跳转到天气预报"})[lang]}</a>
 <header className="top"><div><p className="eyebrow">METEOAI / WEATHER LAB</p><h1>{t(0)}</h1><p className="muted">{t(1)}</p></div><span className="source">Open-Meteo · {t(2)}</span><select aria-label={t(47)} value={lang} onChange={e=>language(e.target.value as Lang)}><option value="es">Español</option><option value="ca">Català</option><option value="en">English</option><option value="zh">中文</option></select><nav className="app-nav" aria-label="MeteoAI"><a href="#forecast">{t(24)}</a><a href="#weather-map">{t(43)}</a><a href="/research">Research</a></nav></header>
 <form onSubmit={search} className="search"><input aria-label={t(3)} required minLength={2} maxLength={100} value={query} onChange={e=>setQuery(e.target.value)} placeholder={t(4)}/><button className="primary">{t(5)}</button><button type="button" onClick={locate}>{t(6)}</button></form>
 {searchError&&<p role="alert">{t(Number(searchError))}</p>}
 <div className="city-results">{cities.map(v=><button key={v.id??v.name+v.latitude+v.longitude} onClick={()=>{setCity(v);setCities([])}}>{v.name} · {v.country}</button>)}</div>
 <section className="favorites"><h2>{t(40)}</h2><div className="city-results">{favorites.map(v=><button key={v.latitude+":"+v.longitude} onClick={()=>setCity(v)}>{v.name}</button>)}<button aria-pressed={saved} onClick={toggleFavorite}>{saved?t(42):t(41)}</button></div></section><section className="hero" id="forecast"><div className="hero-top"><div><p className="eyebrow">{t(12)}</p><h2>{city.name}</h2></div><button onClick={()=>setRefresh(v=>v+1)}>{t(13)}</button></div>
 {error?<p role="alert">{t(Number(error))}</p>:!forecast?<p role="status">{t(14)}</p>:<><div className="reading"><span className="symbol" aria-hidden>{symbol}</span><div><strong>{fmt(c?.temperature_2m,"°")}</strong><p>{t(description)} · {t(15)} {fmt(c?.apparent_temperature,"°")}</p></div></div><p className="muted">{t(16)}: {new Date(forecast.retrieved_at).toLocaleString(locales[lang],{timeZone:forecast.data.timezone})} · {forecast.data.timezone}</p></>}
 </section>
 {forecast&&<><section className="metrics">{[[t(17),fmt(c?.relative_humidity_2m,"%")],[t(18),fmt(c?.wind_speed_10m," km/h")],[t(19),fmt(d?.uv_index_max?.[0])],[t(20),fmt(d?.precipitation_sum?.[0]," mm")],[t(21),String(d?.sunrise?.[0]??"—").split("T").pop()],[t(22),String(d?.sunset?.[0]??"—").split("T").pop()]].map(([label,value])=><article className="panel" key={label}><p className="muted">{label}</p><strong>{value}</strong></article>)}</section>
 <section className="section"><h2>{t(23)}</h2><div className="hourly">{hours.map(({t,i})=><article key={t} className="panel"><p>{t.slice(11,16)}</p><span aria-hidden>{weather(h?.weather_code?.[i])[0]}</span><strong>{fmt(h?.temperature_2m?.[i],"°")}</strong><small>💧 {fmt(h?.precipitation_probability?.[i],"%")}</small></article>)}</div></section>
 <WeatherChart points={hours.map(({t,i})=>({time:t,temperature:typeof h?.temperature_2m?.[i]==="number"?Number(h.temperature_2m[i]):null,probability:typeof h?.precipitation_probability?.[i]==="number"?Number(h.precipitation_probability[i]):null}))} labels={{title:t(44),temp:t(45),rain:t(46),select:t(48)}}/><section className="section"><div className="hero-top"><h2>{t(24)}</h2><div className="toggle">{[7,14].map(n=><button key={n} aria-pressed={days===n} onClick={()=>setDays(n)}>{n} {t(25)}</button>)}</div></div><div className="daily">{d?.time.map((t,i)=><article className="panel day" key={t}><p>{dayLabel(t,lang)}</p><span aria-hidden>{weather(d.weather_code?.[i])[0]}</span><strong>{fmt(d.temperature_2m_max?.[i],"°")} / {fmt(d.temperature_2m_min?.[i],"°")}</strong><small>{fmt(d.precipitation_probability_max?.[i] , "%")} {translate(lang,26)} · {fmt(d.precipitation_sum?.[i]," mm")}</small></article>)}</div></section></>}
 <section className="section panel" id="weather-map"><h2>{t(43)}</h2><WeatherMap key={city.latitude+":"+city.longitude} lang={lang} latitude={city.latitude} longitude={city.longitude} label={t(50)} errorLabel={t(49)}/></section><section className="section panel"><p className="eyebrow">METEOAI LAB</p><h2>{t(27)}</h2><p>{ai===true?t(28):ai===false?t(29):t(30)}</p></section>
 <AIComparison key={city.latitude+":"+city.longitude} latitude={city.latitude} longitude={city.longitude} lang={lang}/><p className="section"><a href="/research">MeteoAI Lab · Research / Investigación / 研究</a></p><footer>{t(31)}: <a href="https://open-meteo.com/">Open-Meteo</a> · {t(32)}</footer></main>
}
