import Link from "next/link";
import report from "./first-report.json";
export const metadata={title:"MeteoAI | Research"};
export default function Research(){
 const rows=report.results;
 const baseline=rows.reduce((s,r)=>s+r.baseline_mae,0)/rows.length;
 const corrected=rows.reduce((s,r)=>s+r.corrected_mae,0)/rows.length;
 return <main className="shell"><Link href="/">← MeteoAI</Link><header className="section"><p className="eyebrow">METEOAI LAB / REAL DATA</p><h1>Research / Investigación</h1><p>Barcelona Fabra · 0200E · GFS Seamless · 2024–2025</p><p className="muted">Retrospective experiment only — not a deployed forecast model. Historical availability has not been verified.</p></header>
 <section className="metrics"><article className="panel"><p>Baseline MAE</p><strong>{baseline.toFixed(2)} °C</strong></article><article className="panel"><p>Random Forest MAE</p><strong>{corrected.toFixed(2)} °C</strong></article><article className="panel"><p>Relative MAE reduction</p><strong>{((1-corrected/baseline)*100).toFixed(1)}%</strong></article></section>
 <section className="section panel"><h2>Daily maximum temperature</h2><p className="muted">Unweighted mean across seven lead times; holdout dates overlap.</p>{rows.map(r=><div key={r.lead_days} style={{marginTop:16}}><p>Day {r.lead_days} · {r.test_days} test days</p><div style={{background:"#8093a7",width:(r.baseline_mae/3*100)+"%",padding:4,borderRadius:4}}>{r.baseline_mae.toFixed(3)} °C</div><div style={{background:"#166a72",width:(r.corrected_mae/3*100)+"%",padding:4,borderRadius:4,marginTop:4}}>{r.corrected_mae.toFixed(3)} °C</div></div>)}</section>
 <section className="section panel"><h2>Evidence and limitations</h2><p>First run: maximum temperature only. Minimum temperature, rain and multi-model results are not available yet. No deployable model was saved.</p><p><a href="https://github.com/TheSky189/MeteoAI/actions/runs/49058756084">Original GitHub Actions run</a> · <a href="https://github.com/TheSky189/MeteoAI/blob/main/frontend/app/research/first-report.json">JSON report</a></p></section></main>
}
