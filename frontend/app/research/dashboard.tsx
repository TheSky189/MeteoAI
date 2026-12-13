"use client";
import {useState,useEffect} from "react";
import first from "./first-report.json";
import second from "./second-report.json";
import third from "./third-report.json";
type Target="max"|"min"|"rain";
const names:Record<string,string>={numerical:"GFS",bias:"Bias correction",climatology:"Climatology",deterministic_wet:"Deterministic wet-day",random_forest:"Random Forest",xgboost:"XGBoost",lightgbm:"LightGBM",selected:"Validation-selected"};
const labels={
 es:["Investigación meteorológica","Temperatura máxima","Temperatura mínima","Probabilidad de lluvia","Experimento retrospectivo, no modelo desplegado.","Promedio por horizonte","Modelo seleccionado","Día","Modelo","Prueba","Referencia","Resultados de la primera investigación","Calibración e intervalos pendientes de nueva ejecución","Las fechas de prueba se solapan. No hay probabilidades originales en el archivo histórico.","Informe original"],
 ca:["Recerca meteorològica","Temperatura màxima","Temperatura mínima","Probabilitat de pluja","Experiment retrospectiu, no model desplegat.","Mitjana per horitzó","Model seleccionat","Dia","Model","Prova","Referència","Resultats de la primera recerca","Calibratge i intervals pendents de nova execució","Les dates de prova se superposen. L'arxiu històric no conté probabilitats originals.","Informe original"],
 en:["Weather research","Maximum temperature","Minimum temperature","Rain probability","Retrospective experiment, not a deployed model.","Mean across horizons","Selected model","Day","Model","Test","Baseline","First research results","Calibration and intervals await a new run","Holdout dates overlap. Historical archive lacks original rain probabilities.","Original report"],
 zh:["气象研究实验室","最高气温","最低气温","降雨概率","历史回溯实验，并非已部署模型。","各预测提前天数平均值","验证集选择模型","预测天数","模型","测试","基准","第一轮研究结果","概率校准及预测区间等待新一轮训练","测试日期重叠，历史档案不含原始降雨概率。","原始报告"]
};
type Lang=keyof typeof labels;
export default function ResearchDashboard(){
 const [lang,setLang]=useState<Lang>("es"),[target,setTarget]=useState<Target>("max");
 useEffect(()=>{try{const v=localStorage.getItem("meteoai-lang");if(v&&v in labels)setLang(v as Lang)}catch{}},[]);
 const t=labels[lang],rows=second.results.filter(r=>r.target===target);
 const baseline=target==="rain"?"climatology":"numerical";
 const score=(r:typeof rows[number],k:string)=>Number((r.holdout as Record<string,number|undefined>)[k==="selected"?r.selected:k]);
 const keys=[baseline,target==="rain"?"deterministic_wet":"bias","random_forest","xgboost","lightgbm","selected"];
 const means=keys.map(k=>({k,v:rows.reduce((s,r)=>s+score(r,k),0)/rows.length}));
 const max=Math.max(...means.map(r=>r.v))*1.15;
 const unit=target==="rain"?"Brier":"MAE °C";
 const calibrated=third.results.filter(r=>r.target===target);
 const extra=({es:["Calibración e incertidumbre","Cobertura real","Anchura del intervalo","Antes","Después","Aceptación histórica"],ca:["Calibratge i incertesa","Cobertura real","Amplada de l’interval","Abans","Després","Acceptació històrica"],en:["Calibration and uncertainty","Empirical coverage","Interval width","Before","After","Historical acceptance"],zh:["概率校准与预测区间","实际覆盖率","区间宽度","校准前","校准后","历史验收"]})[lang];
 return <><header className="section"><p className="eyebrow">METEOAI LAB / REAL DATA</p><h1>{t[0]}</h1><p>Barcelona Fabra · 0200E · GFS Seamless · 2024–2025</p><p className="muted">{t[4]}</p><select aria-label="Language" value={lang} onChange={e=>setLang(e.target.value as Lang)}>{Object.keys(labels).map(l=><option key={l}>{l}</option>)}</select></header>
 <section className="section panel"><div className="toggle">{(["max","min","rain"] as Target[]).map((v,i)=><button key={v} aria-pressed={v===target} onClick={()=>setTarget(v)}>{t[i+1]}</button>)}</div><h2>{t[5]} · {unit}</h2><p className="muted">{t[13]}</p>{means.map(r=><div key={r.k} style={{marginTop:12}}><p>{names[r.k]} · {r.v.toFixed(4)}</p><div style={{height:13,borderRadius:4,background:r.k==="selected"?"#9be5df":"#8093a7",width:(100*r.v/max)+"%"}}/></div>)}</section>
 <section className="section panel"><h2>{t[6]}</h2><div style={{overflowX:"auto"}}><table><thead><tr>{[t[7],t[8],t[10],t[9]].map(v=><th key={v}>{v}</th>)}</tr></thead><tbody>{rows.map(r=><tr key={r.lead_days}><td>{r.lead_days}</td><td>{names[r.selected]}</td><td>{score(r,baseline).toFixed(3)}</td><td>{score(r,"selected").toFixed(3)} ({r.test_days} days)</td></tr>)}</tbody></table></div></section>
 <section className="section panel"><h2>{extra[0]}</h2><p className="muted">{t[4]} · {target==="rain"?"Brier":"90% nominal"}</p><div style={{overflowX:"auto"}}><table><thead><tr>{[t[7],t[8],target==="rain"?extra[3]:extra[1],target==="rain"?extra[4]:extra[2],extra[5]].map(v=><th key={v}>{v}</th>)}</tr></thead><tbody>{calibrated.map(r=><tr key={r.lead_days}><td>{r.lead_days}</td><td>{names[r.selected]??r.selected}</td><td>{target==="rain"?r.uncalibrated.toFixed(4):"interval_empirical_coverage" in r?((r.interval_empirical_coverage??0)*100).toFixed(1)+"%":"—"}</td><td>{target==="rain"&&"calibrated" in r?r.calibrated?.toFixed(4):"interval_mean_width" in r?r.interval_mean_width?.toFixed(2)+" °C":"—"}</td><td>{r.passes_holdout_baseline?"✓":"—"}</td></tr>)}</tbody></table></div><p><a href="https://github.com/TheSky189/MeteoAI/actions/runs/49059651872">Run #3</a> · <a href="https://github.com/TheSky189/MeteoAI/blob/main/frontend/app/research/third-report.json">{t[14]}</a></p></section><section className="section panel"><h2>{t[11]}</h2><p>Random Forest · MAE { (first.results.reduce((s,r)=>s+r.corrected_mae,0)/first.results.length).toFixed(3)} °C</p><p>{t[4]}</p><p><a href="https://github.com/TheSky189/MeteoAI/actions/runs/49058756084">Run #1</a> · <a href="https://github.com/TheSky189/MeteoAI/actions/runs/49059160160">Run #2</a> · <a href="https://github.com/TheSky189/MeteoAI/blob/main/frontend/app/research/second-report.json">{t[14]}</a></p></section></>
}
