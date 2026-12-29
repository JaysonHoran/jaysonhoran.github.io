/* Finite population comparison of two shortlists. No packages or network I/O.
   See Method.md for coverage, optimization, and conditions on the order. */
(function(root){
"use strict";
const limit=120, cap=5000, amountLimit=100000000000;
const validID=/^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,47}$/;
function check(x,msg){if(!x)throw new Error(msg)}
function distinct(items,key){return new Set(items.map(x=>x[key])).size===items.length}
const intake="case_id,currency,amount_cents,current_rank,proposed_rank";
function parse(data,slots){
  check(typeof data==='string'&&data.length<=1500000,"Choose a plain CSV under 1.5 MB.");
  let lines=data.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n');
  check(lines.length>1&&lines.length<=cap+1,"Supply between 1 and 5,000 rows of cases.");
  check(lines.shift()===intake,"The header must match the five example columns in order.");
  const n=lines.length;
  check(Number.isSafeInteger(slots)&&slots>=1&&slots<=n,"Slots must be a whole number from 1 to the number of rows.");
  const rows=lines.map((line,i)=>{
    const a=line.split(','),p="Row "+(i+2)+". ";
    check(a.length===5&&validID.test(a[0]),p+"Use five plain columns with a case code of up to 48 letters, digits, hyphens, dots or underscores. Start with a letter or digit.");
    check(a[1]==="CAD",p+"Use CAD only.");
    check(a.slice(2).every(s=>/^[1-9]\d{0,11}$/.test(s)),p+"Amounts in cents and both ranks must be positive whole numbers without leading zeroes.");
    const [, ,c,l,r]=a.map(Number);
    check(c<=amountLimit,p+"The amount exceeds the CAD 1 billion limit.");
    check(l<=n&&r<=n,p+"Rank exceeds the number of rows.");
    return {id:a[0],c,l,r};
  });
  check(distinct(rows.map(r=>({id:r.id.toUpperCase()})),'id'),"Duplicate case codes, ignoring letter case. Use one line per independent case.");
  check(distinct(rows,'l')&&distinct(rows,'r'),"Ranks must each run from 1 to the number of cases with no ties.");
  const diff=rows.filter(e=>(e.l<=slots)!==(e.r<=slots));
  check(diff.length<=limit,"The two lists differ on more than "+limit+" cases. This version handles up to "+limit+".");
  return {total:n,slots,cases:diff.map(e=>({id:e.id,c:e.c,side:e.l<=slots?'current':'proposed',label:null}))};
}
function order(plan,source){
  // Draw a uniform permutation by rejecting the incomplete final bucket.
  const a=plan.cases.map(r=>({...r})); const space=4294967296;
  const draw=source||(()=>{const r=new Uint32Array(1);globalThis.crypto.getRandomValues(r);return r[0]});
  for(let i=a.length;i>1;i--){
    const top=space-space%i;let z;
    do{z=draw();check(Number.isInteger(z)&&z>=0&&z<space,"Invalid random draw.")}while(z>=top);
    let j=z%i;[a[j],a[i-1]]=[a[i-1],a[j]];
  }
  return {...plan,cases:a};
}
function validate(plan){
  check(plan&&Number.isSafeInteger(plan.total)&&plan.total>=1&&plan.total<=cap&&Number.isSafeInteger(plan.slots)&&plan.slots>=1&&plan.slots<=plan.total,"Invalid batch size or number of slots.");
  check(Array.isArray(plan.cases)&&plan.cases.length<=limit,"Invalid disagreement list.");
  const rows=plan.cases,n=rows.length;
  check(n%2===0&&n/2<=Math.min(plan.slots,plan.total-plan.slots),"List sizes do not reconcile.");
  for(const r of rows){
    check(r&&typeof r.id==='string'&&validID.test(r.id)&&Number.isSafeInteger(r.c)&&r.c>0&&r.c<=amountLimit,"Invalid case code or amount.");
    check(['current','proposed'].includes(r.side)&&[null,0,1].includes(r.label),"Invalid selection or outcome.");
  }
  check(distinct(rows.map(r=>({id:r.id.toUpperCase()})),'id')&&rows.filter(x=>x.side==="current").length===n/2,"Cases repeat or the lists have different sizes.");
  return {total:plan.total,slots:plan.slots,...(plan.illustration===true?{illustration:true}:{}),cases:rows.map(({id,c,side,label})=>({id,c,side,label}))};
}
function chooseTable(n){
  let a=[[1n]];
  for(let i=1;i<=n;i++){
    const r=[1n];
    for(let j=1;j<i;j++)r.push(a[i-1][j]+a[i-1][j-1]);
    r.push(1n);a.push(r);
  }
  return a;
}
// Calibrate the smallest allowed score over a whole random path.
// For fixed K the common denominator C(n,K) drops out of comparisons.
function calibrate(n,K,C){
  const rows=[],scores=new Set();
  for(let t=0;t<=n;t++){
    let line=[],mult=BigInt(t+1);
    for(let j=Math.max(0,t+K-n);j<=Math.min(t,K);j++){
      const score=mult*C[t][j]*C[n-t][K-j];
      line.push([j,score]);scores.add(score);
    }
    rows.push(line);
  }
  const cut=[...scores].sort((a,b)=>a<b?-1:a>b?1:0);
  function survive(v){
    if(v>C[n][K])return 0n;
    let f=[1n];
    for(let t=1;t<=n;t++){
      const g=[];
      for(const [j,x] of rows[t])if(x>=v)g[j]=(f[j-1]||0n)+(f[j]||0n);
      f=g;
    }
    return f[K]||0n;
  }
  let l=0,r=cut.length;
  while(l+1<r){
    let m=Math.floor((l+r)/2);
    if(20n*survive(cut[m])>=19n*C[n][K])l=m;else r=m;
  }
  // Each row is unimodal. At least one full path must survive.
  const win=rows.map(row=>{
    const a=row.filter(([j,x])=>x>=cut[l]);
    check(a.length&&a.at(-1)[0]-a[0][0]+1===a.length,"Unexpected calibration error.");
    return [a[0][0],a.at(-1)[0]];
  });
  return {win,cut:cut[l],paths:survive(cut[l]),total:C[n][K]};
}
let last=-1, cached=null;
function allowed(n){
  if(n===last)return cached;
  const C=chooseTable(n),result=[];
  for(let K=0;K<=n/2;K++){
    const v=calibrate(n,K,C);
    result[K]=v;
    if(K*2!==n)result[n-K]={...v,win:v.win.map(([a,b],t)=>[t-b,t-a])};
  }
  last=n;cached=result;
  return result;
}
function audit(n){
  check(Number.isInteger(n)&&n>=0&&n%2===0&&n<=limit,"Use an even disagreement count from 0 to 120.");
  return allowed(n).map(({win,cut,paths,total})=>[String(cut),String(paths),String(total),win.map(pair=>pair.slice())]);
}
function solve(input){
  const plan=validate(input), rows=plan.cases, n=rows.length, h=n/2;
  const windows=allowed(n);
  let confirmed=0,netKnown=0,exposure=0,delta=0,
  openA=0,openB=0,openAC=0,openBC=0;
  const gains=rows.map(r=>{
    let b=r.side==='proposed';
    if(!b)exposure+=r.c;
    if(r.label===null){
      if(b){openB++;openBC+=r.c}else{openA++;openAC+=r.c}
      return null;
    }
    confirmed++;netKnown+=(b?1:-1)*r.c*r.label;
    delta+=(b?1:-1)*r.label;
    return b?r.label:1-r.label;
  });
  let logical={dl:delta-openA,du:delta+openB,ml:netKnown-openAC,mu:netKnown+openBC};
  let byCount=[];
  const lo=new Float64Array(n+1),hi=new Float64Array(n+1);
  for(let K=h+logical.dl;K<=h+logical.du;K++){
    lo.fill(Infinity);hi.fill(-Infinity);lo[0]=hi[0]=0;
    const win=windows[K].win;let first=0,last=0;
    for(let t=1;t<=n;t++){
      const y=gains[t-1],v=rows[t-1].c,[L,H]=win[t];
      let a=Math.max(L,first+(y===1?1:0)),b=Math.min(H,last+(y===0?0:1));
      if(a>b){first=1;last=0;break}
      for(let j=b;j>=a;j--){
        const take=j>first&&j<=last+1&&y!==0,skip=j>=first&&j<=last&&y!==1;
        lo[j]=Math.min(take?lo[j-1]+v:Infinity,skip?lo[j]:Infinity);
        hi[j]=Math.max(take?hi[j-1]+v:-Infinity,skip?hi[j]:-Infinity);
      }
      first=a;last=b;
    }
    if(first<=last&&first===K&&Number.isFinite(lo[K]))byCount.push({d:K-h,ml:lo[K]-exposure,mu:hi[K]-exposure});
  }
  const band=byCount.length?{dl:byCount[0].d,du:byCount.at(-1).d,ml:Math.min(...byCount.map(x=>x.ml)),mu:Math.max(...byCount.map(x=>x.mu))}:null;
  return {confirmed,n,common:plan.slots-h,neither:plan.total-plan.slots-h,logical,band,byCount};
}
function pack(plan){
  return JSON.stringify({format:'shortlists-1',currency:'CAD',...validate(plan)},null,2);
}
function restore(s){
  check(typeof s==="string"&&s.length<=300000,"Invalid or oversized review file.");
  const r=JSON.parse(s);
  check(r?.format==='shortlists-1'&&r?.currency==="CAD","Use a saved CAD review file.");
  return validate(r);
}
const api={parse,validate,solve,order,pack,restore,intake,limit,audit};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Shortlists=api;
})(globalThis);
