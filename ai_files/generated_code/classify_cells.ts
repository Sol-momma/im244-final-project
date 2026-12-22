// TypeScript cells the AI assistant (Grok Bot) ran to call the decision model. Saved verbatim.
// ===== cell 15 =====
import { decide } from "bot/decision";
import { read, writeFile } from "bot/box";
const base="/workspace/professor-x/im244/final/";
const CRITERIA = {
  value_for_money: "Main complaint is price or value: not worth the money, too expensive, too few or too small items for the price.",
  item_quality_or_selection: "Main complaint is the items themselves: cheap or poor quality, disliked, useless, irrelevant, poorly chosen for the person or pet, boring selection.",
  damaged_or_dead: "Items arrived broken, damaged, crushed, leaking, dead (plants) or expired.",
  missing_or_late: "Box or items missing, never delivered, skipped, or arrived very late.",
  billing_or_cancellation: "Charged unexpectedly, charged after cancelling, auto-renewal, hard to cancel, refund or return refused, forced long commitment.",
  misleading_description: "Product was not as advertised or described (wrong size, different contents than promised, misleading listing).",
  repeated_items: "Received the same or very similar items again across boxes.",
  health_or_safety: "Allergic reaction, skin breakout, illness, unsafe or unhealthy items.",
  other_or_unclear: "No clear complaint reason, or a reason not covered above.",
};
const INSTR_V1 = (k:string)=>`This is a 1- or 2-star Amazon customer review of a subscription box, in \`${k}\` (title and text). Pick the ONE main reason the customer is unhappy. If the review names a specific problem (damage, missing items, billing) and also says 'not worth it', pick the specific problem.`;
const disc = JSON.parse((await read({path:base+"outputs/discovery_60.json",limit:100000})).content);
const items = disc.slice(0,8);
const state:any = {}; const qs:any = {};
items.forEach((r:any,i:number)=>{ state["item"+(i+1)] = {title:r.title, text:r.text}; qs["item"+(i+1)] = {type:"choice", instructions:INSTR_V1("item"+(i+1)), criteria:CRITERIA}; });
const ans:any = await decide({state, questions:qs});
items.forEach((r:any,i:number)=>{ const a=ans["item"+(i+1)]; console.log(r.review_id, a.choice, a.confidence.toFixed(2), "|", (r.title+" :: "+r.text).slice(0,110)); });
await writeFile({path:base+"ai_files/raw_outputs/pilot_v1_discovery8.json", contents:JSON.stringify({prompt_version:"v1",items:items.map((r:any)=>r.review_id),answers:ans},null,1)});
await writeFile({path:base+"ai_files/config/criteria_v1.json", contents:JSON.stringify({criteria:CRITERIA, instruction_template:INSTR_V1("itemN")},null,1)});

// ===== cell 16 =====
import { decide } from "bot/decision";
import { writeFile } from "bot/box";
console.log(disc.find((r:any)=>r.review_id===13684).text.slice(0,700));
const INSTR_V2 = (k:string)=>`This is a 1- or 2-star Amazon customer review of a subscription box, in \`${k}\` (title and text). Pick the ONE main reason the customer is unhappy. Rules: (1) If anything arrived broken, damaged, crushed, dead, dehydrated or expired, choose damaged_or_dead, even if other problems are also named. (2) Otherwise, if a specific problem is named (missing or late items, billing or cancellation, health, not as described, repeated items), choose that specific problem rather than value_for_money. (3) Use value_for_money only when price or value is the main point. (4) Use other_or_unclear only when no reason is given.`;
const st:any={}, q2:any={};
items.forEach((r:any,i:number)=>{ st["item"+(i+1)]={title:r.title,text:r.text}; q2["item"+(i+1)]={type:"choice",instructions:INSTR_V2("item"+(i+1)),criteria:CRITERIA}; });
const a2:any = await decide({state:st,questions:q2});
items.forEach((r:any,i:number)=>{ const a=a2["item"+(i+1)]; console.log(r.review_id, a.choice, a.confidence.toFixed(2)); });
await writeFile({path:base+"ai_files/raw_outputs/pilot_v2_discovery8.json", contents:JSON.stringify({prompt_version:"v2",items:items.map((r:any)=>r.review_id),answers:a2},null,1)});
await writeFile({path:base+"ai_files/config/criteria_v2.json", contents:JSON.stringify({criteria:CRITERIA, instruction_template:INSTR_V2("itemN")},null,1)});

// ===== cell 17 =====
import { decide } from "bot/decision";
import { read, writeFile } from "bot/box";
const C3:any = {...CRITERIA, customer_service:"Main complaint is poor or no response from customer service or the seller (ignored emails, unhelpful support)."};
const INSTR_V3 = (k:string)=>INSTR_V2(k).replace("(3) Use value_for_money","(2b) If an order or box never arrived, choose missing_or_late even if customer service was also bad. (3) Use value_for_money");
const samp = JSON.parse((await read({path:base+"outputs/sample_500.json",limit:100000})).content);
async function classify(list:any[], instr:(k:string)=>string, crit:any){
  const out:any[]=[]; const chunks:any[][]=[]; for(let i=0;i<list.length;i+=8) chunks.push(list.slice(i,i+8));
  let calls=0;
  const run=async(ch:any[])=>{ const s:any={},q:any={}; ch.forEach((r,i)=>{s["item"+(i+1)]={title:r.title,text:r.text}; q["item"+(i+1)]={type:"choice",instructions:instr("item"+(i+1)),criteria:crit};});
    for(let t=0;t<2;t++){ try{ calls++; const a:any=await decide({state:s,questions:q}); return ch.map((r,i)=>({review_id:r.review_id, ...a["item"+(i+1)]})); }catch(e){ console.log("retry",String(e).slice(0,120)); } }
    return ch.map(r=>({review_id:r.review_id, error:true})); };
  for(let i=0;i<chunks.length;i+=4){ const res=await Promise.all(chunks.slice(i,i+4).map(run)); res.forEach(x=>out.push(...x)); }
  return {out, calls};
}
const pilot = await classify(items, INSTR_V3, C3);
console.log(pilot.out.map((x:any)=>x.review_id+":"+x.choice).join(" "));
const main = await classify(samp, INSTR_V3, C3);
console.log("main calls", main.calls, "errors", main.out.filter((x:any)=>x.error).length);
await writeFile({path:base+"ai_files/raw_outputs/pilot_v3_discovery8.json", contents:JSON.stringify(pilot.out,null,1)});
await writeFile({path:base+"ai_files/raw_outputs/main_v3_sample500.json", contents:JSON.stringify(main.out,null,1)});
await writeFile({path:base+"ai_files/config/criteria_v3_final.json", contents:JSON.stringify({model:"Grok Bot decision model (bot/decision decide, choice question; vendor model not exposed)", parameters:{question_type:"choice", items_per_call:8, text_truncated_chars:1500, title_truncated_chars:200, retries:1, temperature:"not exposed"}, criteria:C3, instruction_template:INSTR_V3("itemN")},null,1)});

// ===== cell 18 =====
import { writeFile } from "bot/box";
const chk = samp.slice(0,100);
const v1 = await classify(chk, INSTR_V1, CRITERIA);
console.log("v1 calls", v1.calls, "errors", v1.out.filter((x:any)=>x.error).length);
await writeFile({path:base+"ai_files/raw_outputs/check100_v1.json", contents:JSON.stringify(v1.out,null,1)});

// ===== cell 23 =====
import { decide } from "bot/decision";
import { shell, writeFile } from "bot/box";
const r0 = await shell({command:`cd /workspace/professor-x/im244/final && python3 -c "
import pandas as pd,json
f=pd.read_csv('outputs/keyword_vs_ai_disagreements.csv'); f=f[f.rule.isin(['damaged_or_dead','missing_or_late'])]
s=pd.read_csv('outputs/sample_500.csv').set_index('review_id')
out=[{'review_id':int(r.review_id),'rule':r.rule,'title':str(s.loc[r.review_id,'title'])[:200],'text':str(s.loc[r.review_id,'text'])[:1500]} for r in f.itertuples()]
json.dump(out,open('outputs/recheck_queue.json','w'))
print(len(out))"`});
console.log(r0.stdout);
const q = JSON.parse((await shell({command:"cat /workspace/professor-x/im244/final/outputs/recheck_queue.json"})).stdout);
const Q:any = {damaged_or_dead:"Does the customer say that an item or the box ARRIVED broken, damaged, smashed, leaking, dead (plant/flowers) or expired? Items that broke later during use do not count.", missing_or_late:"Does the customer say that an item or a whole box was missing, not received, never delivered or skipped?"};
const res:any[]=[];
for (let i=0;i<q.length;i+=8){ const ch=q.slice(i,i+8); const s:any={},qs:any={};
  ch.forEach((r:any,j:number)=>{ s["item"+(j+1)]={title:r.title,text:r.text}; qs["item"+(j+1)]={type:"noul",instructions:`About the review in \`item${j+1}\`: `+Q[r.rule]}; });
  const a:any = await decide({state:s,questions:qs});
  ch.forEach((r:any,j:number)=>res.push({review_id:r.review_id, rule:r.rule, p_yes:a["item"+(j+1)].noul}));
}
await writeFile({path:base+"ai_files/raw_outputs/recheck_yesno.json", contents:JSON.stringify({questions:Q, threshold:0.7, results:res},null,1)});
console.log(res.map(x=>`${x.review_id}:${x.rule.slice(0,4)}:${x.p_yes.toFixed(2)}`).join(" "));