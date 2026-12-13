"use client";
import {useEffect,useState} from "react";
type Values={max:number;min:number;rain:number};
type Result={baseline:Values;corrected:Values;models_used:Record<string,string>;kind:string};
export default function AIComparison({latitude,longitude,lang}:{latitude:number;longitude:number;lang:string}){
 const [result,setResult]=useState<Result|null>(null),[status,setStatus]=useState(""),[busy,setBusy]=useState(false);
 const labels=({es:["Comparación IA","Consultar modelo local","Sin modelo validado para esta ubicación","Predicción original","Corrección IA","No disponible"],ca:["Comparació IA","Consulta el model local","Sense model validat per a aquesta ubicació","Predicció original","Correcció IA","No disponible"],en:["AI comparison","Check local model","No validated model for this location","Original forecast","AI correction","Unavailable"],zh:["AI预测对比","查询本地模型","该位置暂无已验证模型","原始预报","AI校正","不可用"]} as Record<string,string[]>)[lang]||[];
 useEffect(()=>{setResult(null);setStatus("");setBusy(false)},[latitude,longitude]);
 async function run(){setBusy(true);setResult(null);setStatus("");try{const r=await fetch("/weather-api/ai/location?latitude="+latitude+"&longitude="+longitude);if(r.status===404){setStatus("missing");return}if(!r.ok)throw Error();setResult(await r.json())}catch{setStatus("error")}finally{setBusy(false)}}
 return <section className="section panel"><h2>{labels[0]}</h2><button disabled={busy} onClick={run}>{labels[1]}</button>{status&&<p role="status">{status==="missing"?labels[2]:labels[5]}</p>}{result&&<div><p>{result.kind==="baseline"?labels[2]:labels[4]}</p><table><thead><tr><th></th><th>{labels[3]}</th><th>{labels[4]}</th></tr></thead><tbody>{(["max","min","rain"] as const).map(k=><tr key={k}><th>{k}</th><td>{k==="rain"?Math.round(result.baseline[k]*100)+"%":result.baseline[k].toFixed(1)+"°C"}</td><td>{result.models_used[k]?(k==="rain"?Math.round(result.corrected[k]*100)+"%":result.corrected[k].toFixed(1)+"°C"):"—"}</td></tr>)}</tbody></table></div>}</section>
}
