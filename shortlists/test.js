/* Node 18+. No external dependencies. */
"use strict";
const {strict:A}=require("node:assert");
const sh=require("./bounds.js"), ex=require("./example.js");
const {solve,parse,pack,restore,order,intake}=sh;
function plan(n){
  return {total:n+2,slots:n/2+1,cases:Array.from({length:n},(_,i)=>({id:"C"+i,c:1+((i*23+7)**2%1087),side:i%2?"proposed":"current",label:null}))};
}
if(process.argv[2]==='--table'){
  // All partial labels in ternary order. Digit 0 is unresolved, 1 clear, 2 duplicate.
  for(let n=0;n<=10;n+=2){
    const p=plan(n);
    for(let k=0;k<3**n;k++){
      let code=k;
      for(const x of p.cases){x.label=[null,0,1][code%3];code=Math.floor(code/3)}
      const r=solve(p);
      const tuple=a=>[a.dl,a.du,a.ml,a.mu];
      process.stdout.write(JSON.stringify([n,k,...tuple(r.logical),...(r.band?tuple(r.band):[null,null,null,null]),...r.byCount.flatMap(x=>[x.d,x.ml,x.mu])])+"\n");
    }
  }
}else{
  let s=ex.frozen;
  A.deepEqual(parse(s,50),parse("\uFEFF"+s.replace(/\n/g,"\r\n"),50));
  for(const bad of [
    s.replace("P001","=1+1"),s.replace("P001","-1"),s.replace("P001","a/1"),s.replace("P001","@x"),
    s.replace("P001","P002"),s.replace("P001","p002"),s.replace("P001","A\tc"),s.replace("P001","zero\0"),
    s.replace("P001","<img>"),s.replace("CAD","EUR"),s.replace(/CAD,\d+/,"CAD,01"),
    s.replace(/CAD,\d+/,"CAD,0"),s.replace(/CAD,\d+/,"CAD,0.1"),s.replace(/CAD,\d+/,"CAD,100000000001"),
    s.replace(/CAD,\d+/,"CAD,1e3"),s.replace(",1,1\n",",2,1\n"),s.replace(",1,1\n",",1,501\n"),
    s.replace(",1,1\n",",1,2\n"),s.replace("case_id","ID"),s.replace("\n","\n\n"),s.repeat(200)
  ])A.throws(()=>parse(bad,50));
  for(const a of [0,501,2.5,NaN,"50"])A.throws(()=>parse(s,a));
  A.throws(()=>parse(intake+"\n"+Array.from({length:122},(_,i)=>[i,"CAD",2,i+1,122-i].join(",")).join("\n"),61));
  let p=parse(s,50),original=pack(p);
  A.deepEqual(restore(original),p);
  for(const bad of ["","{}",original.replace("CAD","USD"),original.replace("null","true"),original.replace("null","1.1"),original.replace("P036","P037"),original.replace("current","proposed"),original.replace("63000","100000000001"),original.replace("63000","0"),original.replace("500,","10,"),original.replace("shortlists-1","shortlists-3")])A.throws(()=>restore(bad));
  let u={...p,x:"private",cases:p.cases.map(x=>({...x,extra:"private"}))};
  A.equal(pack(u),original);
  let draws=[4294967295,4294967295,3,0];
  order(plan(4),()=>draws.shift());A.equal(draws.length,0);
  A.throws(()=>order(p,()=>-1));
  A.throws(()=>order(p,()=>4294967296));
  const all=new Set();
  for(let i=0;i<4;i++)for(let j=0;j<3;j++)for(let k=0;k<2;k++){
    let d=[i,j,k];all.add(order(plan(4),()=>d.shift()).cases.map(x=>x.id).join("."));
  }
  A.equal(all.size,24);A.equal(pack(p),original);
  const large=plan(120);large.cases.forEach(x=>x.c=100000000000);
  const huge=solve(large);A.equal(huge.logical.mu,6000000000000);A.equal(huge.logical.ml,-6000000000000);
  A.equal(huge.byCount.length,121);
  large.cases.forEach((x,i)=>x.label=i<60?i%2:1-i%2);
  const unlikely=solve(large);A.equal(unlikely.band,null);A.deepEqual(unlikely.logical,{dl:0,du:0,ml:0,mu:0});
  A.equal(solve(parse(s,500)).n,0);
  let old={dl:-15,du:15,ml:-2189500,mu:924000};
  for(let i=0;i<=30;i++){
    const r=solve(ex.batch(i));A.equal(r.confirmed,i);
    const t=r.band;
    A.ok(t&&t.dl>=old.dl&&t.du<=old.du&&t.ml>=old.ml&&t.mu<=old.mu);
    A.ok(t.dl<=7&&t.du>=7&&t.ml<=-867000&&t.mu>=-867000);
    old=t;
  }
  A.deepEqual(solve(ex.batch(15)).logical,{dl:-3,du:12,ml:-1475500,mu:-236500});
  A.deepEqual(solve(ex.batch(15)).band,{dl:2,du:12,ml:-1279500,mu:-236500});
  A.deepEqual(solve(ex.batch(30,true)).logical,{dl:7,du:8,ml:-867000,mu:103000});
  A.deepEqual(old,{dl:7,du:7,ml:-867000,mu:-867000});
  const fs=require("node:fs"),io=require("./io.js");
  const read=file=>fs.readFileSync(require("node:path").join(__dirname,file),"utf8").replaceAll("\r\n","\n");
  A.equal(read("cases.csv"),ex.frozen);
  let fixture=restore(read("Worked-example.json"));
  A.deepEqual(fixture,ex.batch(15));
  A.ok(io.verify(fixture,ex.frozen));
  A.ok(!io.verify(fixture,ex.frozen.replace("P040,CAD,970000","P040,CAD,10000")));
  const complete=ex.batch(30);
  A.deepEqual(io.merge(fixture,read("Findings.csv")),complete);
  A.deepEqual(io.merge(complete,io.form(ex.batch(0))),complete);
  A.ok(!io.report(fixture,false).includes("P040"));
  A.match(io.report(fixture,true),/Simultaneous 95%/);
  A.match(io.report(large,true),/No completion/);
  const header="step,case_code,decision\n";
  const patch=io.merge(ex.batch(0),header+"24,case-P064,duplicate\n1,case-P036,clear\n");
  A.equal(patch.cases[23].label,1);A.equal(patch.cases[0].label,0);
  A.equal(sh.solve(patch).confirmed,2);
  for(const item of ["1,case-P036,duplicate","1,case-P036,yes","0,case-P036,clear",
    "1,case-P036,clear,","1,P036,clear","1,case-P037,clear","01,case-P036,clear",
    "1,case-P036,clear\n1,case-P036,clear","1,case-P036,clear\n31,case-P065,clear",
    "1,case-P036,clear\n2,case-P053,clear"])
      A.throws(()=>io.merge(fixture,header+item));
  A.deepEqual(fixture,ex.batch(15));
  console.log("OK. Validation, permutation, save and restore, limits, empty set and worked example.");
}
