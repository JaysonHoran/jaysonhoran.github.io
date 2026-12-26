"use strict";
(()=>{
const selector=$('ticker'),historyMetric=$('seriesType');
selector.innerHTML=option;selector.value='NVDA';
function render(){
 const sample=revenues.filter(x=>x.symbol===selector.value),field=historyMetric.value;
 const pctChange=v=>v===null?'—':(v>0?'+':'')+v.toFixed(1)+'%';
 const cash=v=>v===null?'—':num(v);
 const r=sample[sample.length-1],a=sample.filter(x=>x[field]!=null),isRate=field.endsWith('pct');
 $('fiscal').textContent=names[r.symbol]+' · '+r.fiscal+' · '+sample.length+' releases';
 $('values').innerHTML=[['Revenue',num(r.revenue_m)],['Year over year',pctChange(r.yoy_pct)],['Last four quarters',num(r.four_q_m)],['Four-quarter growth',pctChange(r.four_q_growth_pct)]].map(([k,v])=>'<div class="row"><span>'+k+'</span><strong>'+v+'</strong></div>').join('');
 const max=Math.max(0,...a.map(x=>x[field])),min=Math.min(0,...a.map(x=>x[field])),span=max-min||1;
 let html='<svg role="img" aria-label="'+historyMetric.selectedOptions[0].text+' by fiscal quarter. Exact data in the table below." viewBox="0 0 560 248" xmlns="http://www.w3.org/2000/svg">';
 const x=i=>73+465*i/a.length,y=v=>20+174*(max-v)/span;
 for(let n of [max,(max+min)/2,min]){html+='<path d="M68 '+y(n)+' H542" stroke="#d8ded7" stroke-dasharray="3 3"/><text font-size="12" fill="#506663" x="62" y="'+(y(n)+4)+'" text-anchor="end">'+(isRate?n.toFixed(0)+'%':Math.round(n).toLocaleString('en-US'))+'</text>'}
 html+='<path d="M68 '+y(0)+' H542" stroke="#95aaa4"/>';
 for(let i=0;i<a.length;i++){
  let col=a[i],v=col[field],w=465/a.length;
  html+='<rect x="'+(x(i)+w*.09)+'" y="'+Math.min(y(v),y(0))+'" width="'+w*.82+'" height="'+Math.abs(y(v)-y(0))+'" fill="'+(v<0?'#ad4c2d':col.sample==='Common window'?'#006c59':'#859e97')+'"><title>'+col.fiscal+' · '+(isRate?pctChange(v):num(v))+'</title></rect>';
  if(i===0||i===a.length-1||i===Math.floor(a.length/2))html+='<text fill="#435a58" font-size="13" y="223" x="'+(x(i)+w/2)+'" text-anchor="middle">'+col.fiscal+'</text>';
 }
 $('historyChart').innerHTML=html+'</svg>';
 $('historyRows').innerHTML=[...sample].reverse().map(x=>'<tr><td>'+link(x.url,x.fiscal)+'</td><td>'+x.ended+'</td><td>'+num(x.revenue_m)+'</td><td>'+pctChange(x.qoq_pct)+'</td><td>'+pctChange(x.yoy_pct)+'</td><td>'+cash(x.four_q_m)+'</td><td>'+pctChange(x.four_q_growth_pct)+'</td><td>'+(x.guidance_source?link(x.guidance_source,num(x.original_mid_m)):'—')+'</td><td>'+pctChange(x.surprise_pct)+'</td></tr>').join('');
 $('historyRows').closest('.scroll').scrollTop=0
}
selector.onchange=historyMetric.onchange=render;render();
})();
