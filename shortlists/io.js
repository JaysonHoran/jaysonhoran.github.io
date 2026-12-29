/* Local review interchange. No disk or network access. */
(function(root){
"use strict";
const sh=typeof module==="object"?require('./bounds.js'):root.Shortlists;
function verify(plan,s){
  const fresh=sh.parse(s,plan.slots),p=sh.validate(plan);
  if(fresh.total!==p.total||p.cases.length!==fresh.cases.length)return false;
  const m=new Map(fresh.cases.map(r=>[r.id,r]));
  return p.cases.every(r=>m.get(r.id)?.side===r.side&&m.get(r.id)?.c===r.c);
}
const heading="step,case_code,decision";
function form(plan){
  const rows=sh.validate(plan).cases.map((r,i)=>[i+1,"case-"+r.id,r.label===1?"duplicate":r.label===0?"clear":""].join(","));
  return [heading,...rows].join("\r\n")+"\r\n";
}
function merge(plan,s){
  if(typeof s!=="string"||s.length>90000)throw Error("The decision file is too large.");
  const p=sh.validate(plan);
  const lines=s.replace(/^\uFEFF/,"").replace(/\r\n?/g,"\n").replace(/\n+$/,"").split("\n");
  if(lines.shift()!==heading||!lines.length)throw Error("Save the downloaded decision form as CSV with its original header and at least one row.");
  const seen=new Set();
  for(const [i,line] of lines.entries()){
    const [step,code,d,extra]=line.split(","),idx=Number(step)-1,r=p.cases[idx];
    const err="Decision row "+(i+2)+". ";
    if(extra!==undefined||!/^[1-9]\d{0,2}$/.test(step)||!r||code!=="case-"+r.id)throw Error(err+"The step and code must match the saved review.");
    if(seen.has(step))throw Error(err+"The same step appears twice.");
    seen.add(step);
    const value=d?.toLowerCase().trim();
    if(value==="")continue;
    if(!["duplicate","clear"].includes(value))throw Error(err+"Use duplicate, clear or a blank.");
    const x=Number(value==="duplicate");
    if(r.label!==null&&r.label!==x)throw Error(err+"A previous decision conflicts. Resolve it in the table before importing.");
    r.label=x;
  }
  return p;
}
function report(plan,random){
  const a=sh.solve(plan);
  const lines=[
    "Payment review | proposed minus current | CAD",
    "The amounts below are signed integer cents of gross duplicate face value.",
    "No recovery rate or future result is implied.",
    "",
    "Batch rows: "+plan.total,
    "Slots in each list: "+plan.slots,
    "In both lists: "+a.common,
    "In neither: "+a.neither,
    "Only on each list: "+a.n/2,
    "Decided disagreements: "+a.confirmed+" of "+a.n,
    plan.illustration?"Illustrative sequence, no sampling claim.":"One-time uniform shuffle confirmed by operator: "+(random?"yes":"no"),
    ""
  ];
  function emit(title,v){
    lines.push(title,"  Change in count from "+v.dl+" to "+v.du,
      "  Change in cents from "+v.ml+" to "+v.mu,"");
  }
  emit("Bounds across all possible remaining decisions",a.logical);
  if(random&&a.band){
    emit(plan.illustration?"Simultaneous 95% calculation for illustration only, no coverage claim":"Simultaneous 95% ranges for a fixed batch with a valid design",a.band);
    lines.push("The order must be a single independent uniform draw fixed before adjudication.",
      "Use consistent case definitions and fixed labels. Endpoints may come from different scenarios.",
      "Retained count differences and extreme amount differences in cents",
      "count,min_cents,max_cents",...a.byCount.map(x=>[x.d,x.ml,x.mu].join(",")));
  }else if(random){
    lines.push("No completion passed the calibrated test. Use the full logical bounds.");
  }else{
    lines.push("No random-order range was requested.");
  }
  lines.push("","Keep the frozen inputs, original draw and adjudication evidence separately.");
  return lines.join("\r\n")+"\r\n";
}
const api={form,merge,verify,report};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.ReviewIO=api;
})(globalThis);
