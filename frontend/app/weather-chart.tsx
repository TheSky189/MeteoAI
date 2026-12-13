"use client";
import {useState} from "react";
type Point={time:string;temperature:number|null;probability:number|null};
export default function WeatherChart({points,labels}:{points:Point[];labels:{title:string;temp:string;rain:string;select:string}}){
 const [metric,setMetric]=useState<"temperature"|"probability">("temperature"),[index,setIndex]=useState(0);
 const vals=points.map(p=>p[metric]).filter((v):v is number=>typeof v==="number"&&Number.isFinite(v));
 if(!points.length||!vals.length)return null;
 const low=metric==="probability"?0:Math.min(...vals)-2,high=metric==="probability"?100:Math.max(...vals)+2;
 const x=(i:number)=>28+i*544/Math.max(1,points.length-1),y=(v:number)=>145-(v-low)/(high-low)*120;
 const idx=Math.min(index,points.length-1),unit=metric==="temperature"?"°C":"%";
 return <section className="section panel"><div className="hero-top"><h2>{labels.title}</h2><div className="toggle"><button aria-pressed={metric==="temperature"} onClick={()=>setMetric("temperature")}>{labels.temp}</button><button aria-pressed={metric==="probability"} onClick={()=>setMetric("probability")}>{labels.rain}</button></div></div>
 <svg viewBox="0 0 600 175" role="img" aria-label={labels.title} className="weather-chart">
 {[0,1,2,3].map(i=>{const v=low+(high-low)*i/3;return <g key={i}><line x1="28" x2="572" y1={y(v)} y2={y(v)} stroke="#29435c"/><text x="0" y={y(v)+4} fontSize="10" fill="#a9bdd1">{Math.round(v)}</text></g>})}
 {points.slice(1).map((p,i)=>{const a=points[i][metric],b=p[metric];return a!==null&&b!==null?<line key={i} x1={x(i)} y1={y(a)} x2={x(i+1)} y2={y(b)} stroke="#9be5df" strokeWidth="2.5"/>:null})}
 <line x1={x(idx)} x2={x(idx)} y1="25" y2="145" stroke="#fff" strokeDasharray="4 4"/>
 {points[idx][metric]!==null&&<circle cx={x(idx)} cy={y(points[idx][metric]!)} r="5" fill="#9be5df"/>}
 <text x="28" y="167" fill="#a9bdd1" fontSize="11">{points[0].time.slice(11,16)}</text><text x="572" y="167" textAnchor="end" fill="#a9bdd1" fontSize="11">{points.at(-1)?.time.slice(11,16)}</text>
 </svg><label>{labels.select}: {points[idx].time.replace("T"," ")} · {points[idx][metric]===null?"—":points[idx][metric]+unit}<input aria-label={labels.select} className="chart-range" type="range" min="0" max={points.length-1} value={idx} onChange={e=>setIndex(Number(e.target.value))}/></label></section>
}
