"use strict";
const names={AMD:"AMD",AMZN:"Amazon",FIVE:"Five Below",INTC:"Intel",LULU:"lululemon",META:"Meta",MRVL:"Marvell",NET:"Cloudflare",NVDA:"NVIDIA",TSM:"TSMC"};
const methods={mid:["Midpoint","Take the average of the two ends of the original range. Use the stated amount for point estimates."],high:["High end","Use the top of the original range."],rolling:["Adjusted","Sort the last four ratios of actual sales to midpoint. Average the middle two, then multiply by today’s midpoint."],latest:["Last surprise","Multiply the midpoint by the most recent actual-to-midpoint ratio."],bump:["Plus 2%","Multiply the midpoint by 1.02 for every company and quarter."],flat:["Prior revenue","Use the previous quarter’s reported revenue without adjustment."]};
const chips=['AMD','INTC','MRVL','TSM'],items=Object.keys(names),cols=Object.keys(methods);
const $=id=>document.getElementById(id),pct=x=>x.toFixed(2)+'%',num=x=>x.toLocaleString("en-US",{maximumFractionDigits:3}),sum=v=>v.reduce((a,b)=>a+b,0),link=(u,t)=>'<a target="_blank" rel="noopener noreferrer" href="'+u+'">'+t+'</a>';
const descriptions={mean:"Average of absolute misses divided by each reported result. Each quarter counts equally.",weight:"Total absolute dollars missed divided by total actual revenue. Large issuers have greater influence.",median:"The middle absolute percentage miss. For an even count, average the two middle values."};
const option=items.map(s=>'<option value="'+s+'">'+names[s]+' ('+s+')</option>').join('');
$('issuers').innerHTML=option;$('next').innerHTML=option;
$('definitions').innerHTML=Object.values(methods).map(([k,v])=>'<p><strong>'+k+'</strong> · '+v+'</p>').join('');
let same=[];
function score(rows,method){
 const misses=rows.map(r=>Math.abs(r[method]-r.actual));
 const a=misses.map((v,i)=>v/rows[i].actual).sort((a,b)=>a-b);
 const n=a.length;
 return 100*({mean:sum(a)/n,median:(a[Math.floor((n-1)/2)]+a[Math.floor(n/2)])/2,weight:sum(misses)/sum(rows.map(r=>r.actual))}[$('metric').value]);
}
const wins=rows=>rows.filter(r=>Math.abs(r.rolling-r.actual)<Math.abs(r.mid-r.actual)).length;
function draw(){
 const group=$('group').value,period=$('period').value;
 const set=items.filter(s=>({all:true,noAmazon:s!=="NVDA"&&s!=="AMZN",peers:s!=='NVDA',chips:chips.includes(s),stores:['FIVE','LULU'].includes(s),ex:s!=='NVDA'&&!chips.includes(s)})[group]??s===group);
 same=panel.filter(r=>r.actual!=null&&r.rolling!=null&&set.includes(r.symbol)&&(period==='0'||(period==='1'?r.slot<'2025Q1':r.slot>='2025Q1'))).sort((a,b)=>b.released.localeCompare(a.released)||a.symbol.localeCompare(b.symbol));
 const scores=cols.map(k=>[k,score(same,k)]).sort((a,b)=>a[1]-b[1]);
 $('count').textContent=same.length+' forecasts';
 $('rankings').innerHTML=scores.map(([k,v],i)=>'<div class="bar '+(i===0?'win':'')+'" data-key="'+k+'"><span>'+methods[k][0]+'</span><i><span style="width:'+(100*v/scores[5][1])+'%"></span></i><b>'+pct(v)+'</b></div>').join('');
 $('measure').textContent=descriptions[$('metric').value];
 $('best').textContent=methods[scores[0][0]][0]+' · '+pct(scores[0][1]);
 let gap=score(same,'mid')-score(same,'rolling');
 $('why').textContent=methods[scores[0][0]][1]+' The four-quarter estimate '+(gap>=0?'reduces':'increases')+' the midpoint’s error by '+Math.abs(gap).toFixed(2)+' percentage points in this view.';
 $('won').textContent=wins(same)+' / '+same.length;$('above').textContent=same.filter(r=>r.location==='Above').length+' / '+same.length;
 $('companies').innerHTML=set.map(s=>{const a=same.filter(r=>r.symbol===s),v=cols.map(k=>score(a,k));return '<tr><td><button class="linky" data-id="'+s+'">'+names[s]+'</button></td>'+v.map(x=>'<td class="'+(x===Math.min(...v)?'focus':'')+'">'+pct(x)+'</td>').join('')+'<td>'+wins(a)+' / '+a.length+'</td></tr>'}).join('');
 for(const b of $('companies').querySelectorAll('button'))b.onclick=()=>{$('group').value=b.dataset.id;draw();openEvidence()};
 $('rows').textContent=same.length+' pairs · '+$('group').selectedOptions[0].text+' · newest results first';
 $('ledger').innerHTML=same.map(r=>{
 const d=Math.abs(r.rolling-r.actual)-Math.abs(r.mid-r.actual);
 return '<tr><td>'+r.symbol+' · '+r.fiscal+'</td><td>'+link(r.guidance_source,r.issued)+'</td>'+['low','mid','high','rolling'].map(k=>'<td>'+num(r[k])+'</td>').join('')+'<td>'+link(r.result_source,num(r.actual))+'</td><td class="'+(d<0?'good':'')+'">'+(d<0?'Adjusted':d>0?'Midpoint':'Tie')+'</td></tr>'}).join('');
 $('ledger').closest('.scroll').scrollTop=0;
 
}

function openEvidence(){$('evidence').open=true;$('evidence').scrollIntoView()}
function scenario(){
 const r=panel.find(x=>x.symbol===$('next').value&&x.actual==null),a=+$('actual').value,valid=a>=.001&&a<=1e7;
 const cut=(r.rolling+r.mid)/2,other=(r.rolling+r.high)/2;
 const cash=v=>'$'+v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+'m';
 $('pendingInfo').innerHTML='The adjusted estimate beats the midpoint above <strong>'+cash(cut)+'</strong>. It beats the high end '+(r.rolling>r.high?'above':'below')+' <strong>'+cash(other)+'</strong>.';
 $('nextLabel').textContent=names[r.symbol]+' · '+r.origin_fiscal.replace('Q3',' Q4')+' · US$ millions';
 const gaps=cols.map(k=>Math.abs(r[k]-a)),distance=Math.min(...gaps);
 $('calc').innerHTML='<div class="line small"><span>Rule</span><span>Estimate</span><span>Miss</span></div>'+cols.map((k,i)=>'<div class="line '+(valid&&Math.abs(gaps[i]-distance)<1e-8?'focus':'')+'"><span>'+methods[k][0]+'</span><span>'+num(r[k])+'</span><span>'+(valid?num(gaps[i]):'—')+'</span></div>').join('')+'<div class="small">'+link(r.guidance_source,'Original range · '+r.issued+' ↗')+'</div>';
 const gap=Math.abs(r.rolling-a)-Math.abs(r.mid-a);
 $('outcome').innerHTML=valid?'<strong>'+(Math.abs(gap)<1e-8?'The two estimates tie.':(gap<0?'The adjusted estimate beats the midpoint':'The midpoint beats the adjusted estimate')+' by '+cash(Math.abs(gap))+'.')+'</strong><br>Closest of all six · '+cols.filter(k=>Math.abs(Math.abs(r[k]-a)-distance)<1e-8).map(k=>methods[k][0]).join(' and ')+' ('+pct(100*distance/a)+' error).':$('actual').value?'Enter a positive amount up to 10,000,000.':'Enter possible sales or try either estimate below.';
}
function tryRule(k){$('actual').value=panel.find(x=>x.symbol===$('next').value&&x.actual==null)[k];scenario()}
$('tryHigh').onclick=()=>tryRule('high');$('tryAdjusted').onclick=()=>tryRule('rolling');
const tested=panel.filter(r=>r.symbol!=='NVDA'&&r.actual!=null&&r.rolling>r.high);
const error=(rows,k)=>sum(rows.map(r=>Math.abs(r[k]-r.actual)/r.actual))*100/rows.length;
const better=rows=>rows.filter(r=>Math.abs(r.rolling-r.actual)<Math.abs(r.high-r.actual)).length;
const bySymbol=items.map(s=>[s,tested.filter(r=>r.symbol===s)]).filter(x=>x[1].length);
function cap(){
 const skip=$('omit').getAttribute('aria-pressed')==='true',rows=tested.filter(r=>!skip||!['FIVE','NET'].includes(r.symbol));
 $('omit').textContent=skip?'Restore Five Below and Cloudflare':'Exclude Five Below and Cloudflare';
 $('capSample').textContent=rows.length+' above-range estimates · '+new Set(rows.map(r=>r.symbol)).size+' companies';
 for(const [key,id] of [['high','capHigh'],['rolling','capRoll']]){
  const n=error(rows,key),el=$(id);
  el.querySelector('i span').style.width=(n*40)+'%';el.querySelector('b').textContent=pct(n);
  el.classList.toggle('win',n<error(rows,key==='high'?'rolling':'high'));
 }
 $('capText').innerHTML='The adjusted figure was closer <strong>'+better(rows)+' out of '+rows.length+' times</strong>. '+(skip?'The high end had the smaller average miss.':'It also had the smaller average miss.');
 $('capRows').innerHTML=bySymbol.filter(([s])=>rows.some(r=>r.symbol===s)).map(([s,a])=>'<tr><td><button class="linky" data-ticker="'+s+'">'+names[s]+'</button></td><td>'+a.length+'</td><td>'+better(a)+'</td><td>'+pct(error(a,'high'))+'</td><td>'+pct(error(a,'rolling'))+'</td></tr>').join('');
 for(const b of $('capRows').querySelectorAll('button'))b.onclick=()=>{$('period').selectedIndex=0;$('group').value=b.dataset.ticker;draw();openEvidence()};
}
$('showCases').onclick=()=>{$('caseDetail').open=true;$('caseDetail').scrollIntoView()};
$('omit').onclick=()=>{$('omit').setAttribute('aria-pressed',String($('omit').getAttribute('aria-pressed')!=='true'));cap()};
cap();
function expand(){const el=$(location.hash.slice(1));if(el&&el.tagName==='DETAILS'){el.open=true;el.scrollIntoView()}}
window.addEventListener('hashchange',expand);expand();
function refresh(){$('actual').value='';scenario()}
for(const id of ['group','period','metric'])$(id).onchange=draw;
$('next').onchange=refresh;$('actual').oninput=scenario;
$('reset').onclick=()=>{for(const x of ['group','period','metric'])$(x).selectedIndex=0;draw()};
$('download').onclick=()=>{
 const keys=Object.keys(same[0]),csv=[keys.join(','),...same.map(r=>keys.map(k=>'"'+String(r[k]).replaceAll('"','""')+'"').join(','))].join('\r\n');
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='guidance-'+$('group').value+'-'+$('period').value+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
draw();$('next').value='FIVE';$('actual').value='2010';scenario();
// Back can restore form values without firing input or change.
window.addEventListener('pageshow', () => {
 draw();
 scenario();
 // Ask the calendar and history views to use their own change handlers.
 for(const id of ['period-cut','ticker']) $(id).dispatchEvent(new Event('change'));
}, {once:true});
