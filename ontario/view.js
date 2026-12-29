'use strict';
const el=id=>document.getElementById(id),fmt=n=>Math.round(n).toLocaleString('en-CA'),money=n=>(n<0?'−':'')+'$'+fmt(Math.abs(n)),short=n=>Math.abs(n)>=1e6?(n<0?'−':'')+'$'+(Math.abs(n)/1e6).toLocaleString('en-CA',{maximumFractionDigits:2})+'m':money(n);
const list=new Map,byName=new Map;
for(let r of data){if(!list.has(r[1]))list.set(r[1],[]);list.get(r[1]).unshift(r);byName.set(r[2],r[1])}
const ids=[...list.keys()].sort((a,b)=>list.get(a)[0][2].localeCompare(list.get(b)[0][2])), years=[2019,2020,2021,2022,2023,2024,2025],sub=data.filter(r=>r[28]);
const recordsByYear=new Map(data.map(r=>[r[1]+'-'+r[0],r]));
const previous=(id,year)=>recordsByYear.get(id+'-'+year);
const fixed=ids.filter(i=>list.get(i).length===7&&list.get(i).every(r=>r[13]>0));
const balanced=ids.filter(i=>list.get(i).length===7);
let matches=[];
el('pair-year').replaceChildren(...years.slice(1).map(y=>new Option((y-1)+' to '+y,y)));
el('pair-year').value=2022;
function compare(){
  const tier=el('tier').value,cohort=el('cohort').value;
  const base=cohort==='available'?ids:cohort==='complete'?balanced:fixed;
  const selected=base.filter(i=>tier==='all'||list.get(i)[0][3]===tier);
  let bars='';
  for(let y of years){
    const s=selected.map(i=>previous(i,y)).filter(r=>r&&r[13]>0);
    const n=s.filter(r=>r[18]<0).length,pc=100*n/s.length;
    const cl=y===2021||y===2022?'keyyear':'';
    bars+='<span class="'+cl+'">'+y+'</span><div class="'+cl+'"><b style="width:'+pc+'%"></b></div><span class="fraction">'+n+' of '+s.length+'</span><span class="fnum '+cl+'">'+pc.toFixed(1)+'%</span>';
  }
  el('bars').innerHTML=bars;
  el('coverage').textContent=cohort==='always_surplus'?'The same '+selected.length+' municipalities each year. This group excludes occasional deficits.':cohort==='complete'?'All '+selected.length+' municipalities filed every year. Only surplus years enter each bar.':'Across '+selected.length+' municipal IDs, the denominator varies with coverage and the sign of each result.';
  const year=Number(el('pair-year').value);
  const pairs=selected.map(id=>[previous(id,year-1),previous(id,year)]).filter(a=>a.every(r=>r&&r[13]>0));
  const moves=Array.from({length:4},(_,i)=>pairs.filter(([a,b])=>2*Number(a[18]<0)+Number(b[18]<0)===i));
  const [flat,start,stop,both]=moves.map(a=>a.length);
  el('pair-label').textContent=el('cohort').selectedOptions[0].text+'  ·  '+el('tier').selectedOptions[0].text;
  el('pair-caption').textContent=pairs.length+' municipalities with surpluses in both years';
  el('pair-head').innerHTML='<tr><th scope="col">'+(year-1)+' ↓</th><th scope="col">'+year+' no fall</th><th scope="col">'+year+' fall</th></tr>';
  el('pair-table').innerHTML='<tr><th scope="row">No fall</th><td>'+flat+'</td><td class="flip">'+start+'</td></tr><tr><th scope="row">Fall</th><td class="stop">'+stop+'</td><td>'+both+'</td></tr>';
  el('pair-result').innerHTML='The number with a decline '+(start>stop?'rose from ':start<stop?'fell from ':'held at ')+'<b>'+(stop+both)+(start===stop?'':' to '+(start+both))+'</b>. In '+year+', <b>'+start+'</b> moved from no fall to a fall, <b>'+stop+'</b> went the other way and <b>'+both+'</b> had a decline in both years.';
  matches=moves[1].map(a=>a[1]);
  el('jump').replaceChildren(...matches.map(r=>new Option(r[2]+' · '+r[1],r[1])));
  el('jump-pair').hidden=!matches.length;
}
el('pair-year').onchange=el('tier').onchange=el('cohort').onchange=compare;
function inspectTown(id,year){
  go(id,year);el('town').focus({preventScroll:true});el('returns').scrollIntoView({block:'start'});
}
el('jump-go').onclick=()=>inspectTown(+el('jump').value,+el('pair-year').value);
el('see-v').onclick=()=>inspectTown(19028,2022);
const vRows=[previous(19028,2021),previous(19028,2022)];
const millions=v=>(v<0?'−':'')+(Math.abs(v)/1e6).toFixed(2);
function contributions(include){
 const amounts=[['Annual surplus',r=>r[13]],['All capital acquisitions',r=>r[29]+r[31]]];
 if(!include)amounts.splice(0,2,['Surplus excluding contributions',r=>r[13]+r[31]],['Cash purchases only',r=>r[29]]);
 amounts.push(['Other items',r=>r[30]+r[33]+r[34]+r[16]],['Change in net financial assets',r=>r[18]]);
 for(const r of vRows)if(amounts.slice(0,3).reduce((n,[label,get])=>n+get(r),0)!==r[18])throw Error("Vaughan reconciliation failed");
 el('v-table').innerHTML=amounts.map(([k,fn],idx)=>'<tr class="'+(idx===3?'total':'')+'"><th scope="row">'+k+'</th>'+vRows.map(r=>'<td>'+millions(fn(r))+'</td>').join('')+'</tr>').join('');
 el('include').setAttribute('aria-pressed',String(include));el('exclude').setAttribute('aria-pressed',String(!include));
 el('contrib-explain').textContent=include?'The first two rows each include $184.84 million of contributed assets in 2021 and $285.44 million in 2022, with opposite signs.':'Taking contributions out of both rows reduces the 2022 surplus to $73.24 million. The $31.48 million decline is unchanged.';
}
el('include').onclick=()=>contributions(true);el('exclude').onclick=()=>contributions(false);contributions(true);
compare();

function plot(r){
 const vs=[r[13],r[15],r[16],r[17],r[18]],ns=['Surplus','Capital','Other','Remeas.','Change'];
 if(vs[0]<0)ns[0]='Deficit'
 const st=[0,vs[0],vs[0]+vs[1],vs[0]+vs[1]+vs[2],0],en=st.map((v,i)=>v+vs[i]),lo=Math.min(...st,...en),hi=Math.max(...st,...en),y=v=>20+139*(hi-v)/(hi-lo||1);
 let s='<svg role="img" aria-label="Cumulative change, figures in the accompanying table" viewBox="0 0 390 201"><line x1="0" x2="390" y1="'+y(0)+'" y2="'+y(0)+'" stroke="#76928e"/>';
 for(let i=0;i<5;i++){let x=78*i+9,a=y(st[i]),b=y(en[i]),top=Math.min(a,b),high=Math.abs(a-b);
 if(i<4)s+='<line x1="'+(x+60)+'" y1="'+b+'" x2="'+(x+78)+'" y2="'+b+'" stroke="#628280" stroke-dasharray="3 2"/>';
 s+='<rect x="'+x+'" y="'+top+'" width="60" height="'+(vs[i]?Math.max(high,1.2):0)+'" fill="'+(i===4?'#153846':vs[i]<0?'#b65130':'#137368')+'"><title>'+ns[i]+' '+money(vs[i])+'</title></rect><text font-size="13" fill="#2e4d55" x="'+(x+30)+'" y="186" text-anchor="middle">'+ns[i]+'</text>'}
 el('chart').innerHTML=s+'</svg>'
}
const row=(s,v,em=false)=>'<tr class="'+(em?'total':'')+'"><th scope="row">'+s+'</th><td>'+money(v)+'</td></tr>';
let active;
function render(){
 const a=list.get(+el('mun').value),r=a.find(r=>r[0]===+el('yr').value)||a[0];active=r
 el('id').textContent=r[0]+'  /  '+r[3]+'  /  ID '+r[1];el('town').textContent=r[2]
 el('measure').textContent=(r[13]===0?'Break-even':short(Math.abs(r[13]))+(r[13]>0?' surplus':' deficit'))+' · '+(r[18]?short(Math.abs(r[18]))+(r[18]<0?' fall':' rise'):'no change')
 plot(r);
 const v=r[18]-r[15];el('demo').textContent='Set aside the capital subtotal and the change would be '+money(v)+'. '+(r[28]&&Math.round(v*100)>=0?'That subtotal is large enough to reverse the sign.':r[28]?'The other adjustments alone outweigh the surplus.':'All other entries stay fixed in this comparison.')
 el('table').innerHTML=row('Annual result',r[13])+row('Capital assets',r[15])+row('Other assets',r[16])+row('Remeasurement',r[17])+row('Net change',r[18],true)+row('Opening, restated',r[21])+(r[22]?row('Other comprehensive income',r[22]):'')+row('Closing position',r[23],true)+row('Schedule 70 cross-check',r[26])
 el('breakdown').innerHTML=['1020 Acquisitions','1030 Amortization','1031 Contributions','1032 Construction in progress','1040 Loss (gain) on sale','1050 Sale proceeds','1060 Write-downs','1070 Other','1071 Other'].map((label,i)=>row(label,r[29+i])).join('')+row('1099 Capital subtotal',r[15],true)
 el('check').textContent=Math.abs(r[27])>1?'Schedules 53 and 70 differ by '+money(r[27])+' in the December 23 extract.':'Both schedules agree within $1.'
 let u='https://efis.fma.csc.gov.on.ca/fir/wp-content/uploads/fir-files/open-data/by-schedule-and-year/2019-on/VIEWFIR'+r[0]+'-'
 el('source').innerHTML='Ontario source files (ZIP) &nbsp; '+[10,40,53,70].map(s=>'<a href="'+u+s+'.zip">S'+s+'</a>').join(' &nbsp; ')+(r[1]===20002&&r[0]===2025?'<br>FIR basis. See the Toronto comparison below.':r[1]===19028&&[2021,2022].includes(r[0])?'<br><a href="#vaughan">Compare Vaughan’s audited figures ↑</a>':'')
}
function pick(y){
 const a=list.get(+el('mun').value);el('yr').replaceChildren(...a.map(r=>new Option(r[0],r[0])));if(a.some(r=>r[0]===y))el('yr').value=y;render()
}
function choices(choose,yr){
 const norm=x=>x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,''),s=norm(el('q').value.trim()),set=ids.filter(i=>list.get(i).some(r=>norm(r[2]+' '+i).includes(s)))
 el('status').textContent=set.length?set.length+(set.length===1?' municipality':' municipalities'):'No matching municipality. Try another name or ID.'
 el('status').classList.toggle('empty',!set.length)
 el('case').hidden=el('yr').disabled=el('mun').disabled=!set.length
 if (!set.length){el('mun').replaceChildren();el('yr').replaceChildren()}
 if(!set.length)return
 el('mun').replaceChildren(...set.map(i=>new Option(list.get(i)[0][2]+'  ·  '+i,i)))
 if(set.includes(choose))el('mun').value=choose;pick(yr)
}
function go(id,y){el('q').value='';choices(id,y)}
el('q').oninput=()=>choices(active?.[1],active?.[0]);el('mun').onchange=()=>pick(+el('yr').value);el('yr').onchange=render
document.querySelectorAll('[data-town]').forEach(b=>b.onclick=()=>go(byName.get(b.dataset.town),+b.dataset.year))
el('next').onclick=()=>{const v=sub[(sub.indexOf(active)+1)%sub.length];go(v[1],v[0])}
go(19028,2022)
// Back can restore form values without firing input or change.
window.addEventListener('pageshow', () => {
  const jump = el('jump').value;
  compare();
  if (matches.some(r => String(r[1]) === jump)) el('jump').value = jump;
  choices(+el('mun').value, +el('yr').value);
}, {once:true});

