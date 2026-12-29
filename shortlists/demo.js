"use strict";
if(location.protocol==="file:"){
  for(const link of document.links)if(link.protocol==="file:"&&link.pathname.endsWith("/"))link.pathname+="index.html";
}
const $=id=>document.getElementById(id);
function fmt(v,money=false,signed=true){
  const s=v<0?"−":signed&&v>0?"+":"";
  return s+(money?"$":"")+(Math.abs(v)/(money?100:1)).toLocaleString("en-CA");
}
function range(l,h,money=false){
  return fmt(l,money)+(h===l?"":" to "+fmt(h,money));
}
function draw(id,l,h,width){
  const rail=$(id).querySelector(".rail i"),start=50+l/(width*2)*100;
  rail.style.left=l===h?"calc("+start+"% - 2px)":start+"%";
  rail.style.width=(h-l)/(width*2)*100+"%";
  rail.style.backgroundColor=l>0?"#99e0be":h<0?"#ffba8e":"#f7d79f";
}
function update(){
  const t=+$("step").value,delay=$("delay").checked;
  const p=Example.batch(t,delay);
  const {confirmed,n,logical:a,band:b}=Shortlists.solve(p);
  $("seen").value=t+" of "+n;
  for(const el of document.querySelectorAll("[data-t]"))el.setAttribute("aria-pressed",String(+el.dataset.t===t));
  const used=t+35;
  $("effort").textContent=used+" reviews opened. "+(used>50?(used-50)+" beyond capacity. ":"")+(delay&&t>=11?"Case P040 is pending. ":delay?"P040 comes up at step 11. ":"")+confirmed+" of 30 differences resolved.";
  const {dl,du,ml,mu}=a;
  $("count").textContent=range(dl,du);
  $("value").textContent=range(ml,mu,true);
  draw("counts",dl,du,15);draw("money",ml,mu,2189500);
  let h,s;
  if(confirmed===n){
    h="Seven more duplicates, $8,670 less in value.";
    s="The 15 new picks catch 10 duplicates worth $5,340. The 15 they replace catch only three, worth $14,010.";
  }else if(dl>0&&mu<0){
    h="More duplicates, fewer dollars.";
    s="Switching adds at least "+dl+" duplicate"+(dl===1?"":"s")+" but drops at least "+fmt(-mu,true,false)+" of face value. The remaining answers cannot change either result.";
  }else if(dl>0){
    h="More duplicates. The dollars are still open.";
    s="The $9,700 answer matters. A duplicate there counts for the current list. If it is clear, the proposed list could still win on value.";
  }else if(mu<0){
    h="The current list wins on value.";
    s="Even the best possible finish leaves it "+fmt(-mu,true,false)+" behind. "+(dl===0?"It could tie or win on count.":"The number of duplicates could still go either way.");
  }else{
    h="Either list could still win.";
    s=(delay&&t>=11?"The $9,700 payment is still open. ":"")+"The unresolved cases can change which list wins on both count and value.";
  }
  $("headline").textContent=h;
  $("readout").textContent=s;
  $("checked").textContent=confirmed+(confirmed===1?" answer":" answers");
  $("tightcount").textContent=b?range(b.dl,b.du):"Use full range";
  $("tightmoney").textContent=b?range(b.ml,b.mu,true):"Use full range";
  const rows=[],net={current:[0,0,0,0],proposed:[0,0,0,0]};
  p.cases.forEach((x,i)=>{
    let tr=document.createElement("tr");
    const held=x.label===null&&i<t;
    if(held)tr.className="held";
    else if(x.label===null)tr.className="waiting";
    const status=held?"Delayed":x.label===null?"Open":x.label?"Duplicate":"Clear";
    for(const y of [i+1,x.id,x.side==="current"?"Current":"Proposed",fmt(x.c,true,false),status]){
      let td=document.createElement("td");td.textContent=y;tr.append(td);
    }
    rows.push(tr);
    const g=net[x.side];
    if(x.label===1){g[0]++;g[1]+=x.c}
    if(x.label===null){g[2]++;g[3]+=x.c}
  });
  $("answers").replaceChildren(...rows);
  const [k,v,j,w]=net.current,[r,f,o,z]=net.proposed;
  $("calc").textContent="Known duplicates among the exclusive picks. Proposed "+r+" ("+fmt(f,true,false)+"), current "+k+" ("+fmt(v,true,false)+"). The difference so far is "+fmt(r-k)+" cases and "+fmt(f-v,true)+".";
  $("calc2").textContent="Still open. The current list could add up to "+j+" cases ("+fmt(w,true,false)+"). The proposed list could add up to "+o+" ("+fmt(z,true,false)+"). Subtract the first amounts for the lower limits and add the second for the upper limits.";
}
$("delay").addEventListener("change",update);
$("step").addEventListener("input",update);
for(const el of document.querySelectorAll("[data-t]"))el.addEventListener("click",()=>{$("step").value=el.dataset.t;update()});
$("missing").addEventListener("click",()=>{
  $("delay").checked=true;$("step").value=30;update();
  $("delay").focus({preventScroll:true});$("delay").scrollIntoView({block:"center"});
});
update();
// Back can restore form values without firing input or change.
window.addEventListener('pageshow', update, {once:true});
