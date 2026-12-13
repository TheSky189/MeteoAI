"use client";
import {useEffect,useRef,useState} from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
export default function WeatherMap({latitude,longitude,label,errorLabel,lang}:{latitude:number;longitude:number;label:string;errorLabel:string;lang:string}){
 const container=useRef<HTMLDivElement>(null),map=useRef<maplibregl.Map|null>(null),marker=useRef<maplibregl.Marker|null>(null);
 const [failed,setFailed]=useState(false),[grid,setGrid]=useState<{latitude:number;longitude:number;temperature:number|null;rain:number|null;wind:number|null}[]>([]),[metric,setMetric]=useState<"temperature"|"rain"|"wind">("temperature"),[gridError,setGridError]=useState(false);
 const markers=useRef<maplibregl.Marker[]>([]);
 const labels=({es:["Cargar mapa meteorológico","Temperatura","Lluvia","Viento"],ca:["Carrega el mapa meteorològic","Temperatura","Pluja","Vent"],en:["Load weather grid","Temperature","Rain","Wind"],zh:["加载天气图层","气温","降雨","风速"]} as Record<string,string[]>)[lang];
 async function load(){setGridError(false);try{const r=await fetch("/weather-api/map-weather?latitude="+latitude+"&longitude="+longitude);if(!r.ok)throw Error();setGrid((await r.json()).points)}catch{setGridError(true)}}
 useEffect(()=>{markers.current.forEach(v=>v.remove());markers.current=[];const m=map.current;if(!m)return;for(const p of grid){const el=document.createElement("span");el.className="grid-marker";const v=p[metric];el.textContent=typeof v==="number"?v.toFixed(1)+({temperature:"°",rain:" mm",wind:" km/h"}[metric]):"—";markers.current.push(new maplibregl.Marker({element:el}).setLngLat([p.longitude,p.latitude]).addTo(m))}return()=>{markers.current.forEach(v=>v.remove());markers.current=[]}},[grid,metric]);
 useEffect(()=>{
  if(!container.current)return;
  try{
   const m=new maplibregl.Map({container:container.current,style:"https://tiles.openfreemap.org/styles/liberty",center:[0,0],zoom:8});
   map.current=m; m.addControl(new maplibregl.NavigationControl(),"top-right");
   marker.current=new maplibregl.Marker({color:"#0891b2"}).setLngLat([0,0]).addTo(m);
   m.on("error",()=>setFailed(true));m.on("load",()=>setFailed(false));
   return()=>{marker.current?.remove();m.remove();map.current=null;marker.current=null};
  }catch{setFailed(true)}
 },[]);
 useEffect(()=>{map.current?.jumpTo({center:[longitude,latitude]});marker.current?.setLngLat([longitude,latitude]);},[latitude,longitude]);
 return <div><div className="toggle"><button onClick={load}>{labels[0]}</button>{(["temperature","rain","wind"] as const).map((v,i)=><button key={v} aria-pressed={metric===v} onClick={()=>setMetric(v)}>{labels[i+1]}</button>)}</div>{gridError&&<p role="alert">{errorLabel}</p>}<div className="weather-map" ref={container} aria-label={label}/>{failed&&<p role="status">{errorLabel}</p>}<p className="muted">{label}: {latitude.toFixed(3)}, {longitude.toFixed(3)}</p></div>
}
