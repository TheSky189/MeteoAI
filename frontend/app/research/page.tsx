import Link from "next/link";
import ResearchDashboard from "./dashboard";
export const metadata={title:"MeteoAI | Research"};
export default function Research(){
 return <main className="shell"><Link href="/">← MeteoAI</Link><ResearchDashboard/></main>
}
