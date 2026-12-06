'use client';
import {useState} from 'react';
import {lanSeeds,lanTeams,type Tournament} from '../lib/tournament';
export default function SeedEditor({data,save,busy}:{data:Tournament;save:(p:Record<string,unknown>)=>Promise<void>;busy:boolean}){
 const [seeds,setSeeds]=useState(lanSeeds(data));
 function swap(index:number,id:string){const next=[...seeds];const previous=next.indexOf(id);[next[index],next[previous]]=[next[previous],next[index]];setSeeds(next)}
 return <section className="panel seed-editor"><h3>LAN seeding</h3><p>Select a team for a seed to swap its position with the team already there. Seeds 1 and 2 receive quarterfinal byes. Saved seeding clears results whose teams change.</p><div className="seed-grid">{seeds.map((id,i)=><label key={i}>Seed {i+1}<select disabled={busy} value={id} onChange={e=>swap(i,e.target.value)}>{lanTeams(data).map(t=><option key={t.id} value={t.id}>{t.name}</option>)}</select></label>)}</div><button className="primary" disabled={busy} onClick={()=>save({type:'seeds',seeds})}>Save seed order</button></section>
}
