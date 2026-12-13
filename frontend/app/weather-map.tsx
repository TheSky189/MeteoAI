"use client";
import {useEffect,useRef,useState} from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
export default function WeatherMap({latitude,longitude,label,errorLabel}:{latitude:number;longitude:number;label:string;errorLabel:string}){
 const container=useRef<HTMLDivElement>(null),map=useRef<maplibregl.Map|null>(null),marker=useRef<maplibregl.Marker|null>(null);
 const [failed,setFailed]=useState(false);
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
 return <div><div className="weather-map" ref={container} aria-label={label}/>{failed&&<p role="status">{errorLabel}</p>}<p className="muted">{label}: {latitude.toFixed(3)}, {longitude.toFixed(3)}</p></div>
}
