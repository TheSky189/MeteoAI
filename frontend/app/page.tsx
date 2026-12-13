"use client";
import { useEffect, useState } from "react";
type City = {id?:number;name:string;latitude:number;longitude:number;country?:string};
type Forecast = {source:string;retrieved_at:string;data:{timezone:string;current?:{temperature_2m:number;relative_humidity_2m:number;wind_speed_10m:number};daily:{time:string[];temperature_2m_max:(number|null)[];temperature_2m_min:(number|null)[];precipitation_probability_max:(number|null)[]}}};
const initial = {name:"Barcelona",latitude:41.3874,longitude:2.1686};
export default function Home(){
  const [city,setCity]=useState<City>(initial);
  const [query,setQuery]=useState("");
  const [cities,setCities]=useState<City[]>([]);
  const [forecast,setForecast]=useState<Forecast|null>(null);
  const [error,setError]=useState("");
  const [searchError,setSearchError]=useState("");
  useEffect(()=>{
    const controller=new AbortController();
    setForecast(null);setError("");
    fetch("/weather-api/forecast?latitude="+city.latitude+"&longitude="+city.longitude,{signal:controller.signal})
      .then(r=>{if(!r.ok)throw Error();return r.json()})
      .then(setForecast).catch(()=>{if(!controller.signal.aborted)setError("No se pudo obtener la predicción. Inténtalo más tarde.")});
    return ()=>controller.abort();
  },[city]);
  async function search(e:React.FormEvent){
    e.preventDefault();setSearchError("");setCities([]);
    try{const r=await fetch("/weather-api/cities?q="+encodeURIComponent(query));if(!r.ok)throw Error();const data=await r.json();setCities(data.results);if(!data.results.length)setSearchError("No se encontraron ciudades.");}
    catch{setSearchError("No se pudo buscar la ciudad.");}
  }
  const format=(v:number|null|undefined,unit:string)=>v==null?"—":v+unit;
  return <main className="mx-auto max-w-6xl px-5 py-10">
    <header className="flex flex-wrap items-center justify-between gap-4"><div><p className="text-sm tracking-widest text-cyan-300">METEOAI / 0.1</p><h1 className="text-4xl font-semibold">El tiempo, con datos.</h1></div><span className="text-sm text-slate-400">Predicción numérica · Open-Meteo</span></header>
    <form onSubmit={search} className="mt-8 flex gap-2"><input aria-label="Ciudad" minLength={2} maxLength={100} required value={query} onChange={e=>setQuery(e.target.value)} placeholder="Buscar ciudad" className="min-w-0 flex-1 rounded-xl border border-slate-600 bg-slate-900 p-3"/><button className="rounded-xl bg-cyan-300 px-5 font-semibold text-slate-950">Buscar</button></form>
    {searchError&&<p role="alert">{searchError}</p>}
    <div className="my-3 flex flex-wrap gap-2">{cities.map(c=><button key={c.id??c.name+":"+c.latitude+":"+c.longitude} onClick={()=>{setCity(c);setCities([])}} className="rounded-lg bg-slate-800 p-3">{c.name} · {c.country}</button>)}</div>
    <section className="mt-6 rounded-3xl border border-slate-700 bg-slate-900 p-7"><h2 className="text-2xl">{city.name}</h2>
    {error?<p role="alert">{error}</p>:!forecast?<p role="status">Cargando datos…</p>:<><p className="my-4 text-6xl font-semibold">{format(forecast.data.current?.temperature_2m,"°C")}</p><p>Humedad {format(forecast.data.current?.relative_humidity_2m,"%")} · Viento {format(forecast.data.current?.wind_speed_10m," km/h")}</p><p className="mt-4 text-sm text-slate-400">Consulta: {new Date(forecast.retrieved_at).toLocaleString("es-ES")} · {forecast.data.timezone}</p></>}
    </section>
    {forecast&&<section className="mt-8"><h2 className="mb-4 text-xl font-semibold">Próximos días</h2><div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">{forecast.data.daily.time.map((day,i)=><article key={day} className="rounded-xl border border-slate-700 p-4"><p>{day}</p><p className="my-2 text-xl font-semibold">{format(forecast.data.daily.temperature_2m_max[i],"°")} / {format(forecast.data.daily.temperature_2m_min[i],"°")}</p><p className="text-sm text-cyan-200">Lluvia {format(forecast.data.daily.precipitation_probability_max[i],"%")}</p></article>)}</div></section>}
    <footer className="mt-10 text-sm text-slate-400">Datos de <a className="underline" href="https://open-meteo.com/">Open-Meteo</a>. No es una predicción IA propia ni un servicio oficial de alertas.</footer>
  </main>
}
