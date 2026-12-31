(() => {
  const el = id => document.getElementById(id);
  const rows = JSON.parse(el('inputs').textContent).map(([name, b, f, c, a, sep, dec, prior]) =>
    ({name,b,f,c,a,sep,dec,prior,d:a-f,gap:Math.abs(a-f),budget:b,movement:Math.abs((c-a)-(b-f))}));
  const money = (n, sign=false) => (n<0?'−':sign && n>0?'+':'') + '$' + Math.abs(n).toLocaleString('en-CA');
  const mm = n => '$' + (n/1e6).toLocaleString('en-CA',{minimumFractionDigits:1,maximumFractionDigits:1}) + ' million';
  const small = n => (n<0?'−':n>0?'+':'') + (Math.abs(n)/1e6).toFixed(1);
  const sum = (a, fn) => a.reduce((v,r)=>v+fn(r),0);
  const scope = el('scope'), order = el('sort'), count = el('count');
  const escape = t => t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  const pdf = ['https://www.toronto.ca/legdocs/mmis/2025/ex/bgrd/backgroundfile-260507.pdf#page=',
    'https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288992.pdf#page='];
  function breakdown(r,i){
    const line = (label,x,y)=>'<tr><th scope="row">'+label+'</th><td>'+money(x)+'</td><td>'+money(y)+'</td><td>'+money(y-x,true)+'</td></tr>';
    return '<tr id="detail'+i+'" class="detail" hidden><td colspan="5">'+
      '<table><caption>'+escape(r.name)+' · CAD</caption><thead><tr><th scope="col">Measure</th><th scope="col">September</th><th scope="col">Year end</th><th scope="col">Change</th></tr></thead><tbody>'+
      line('Budget',r.b,r.c)+line('Spending',r.f,r.a)+line('Unspent',r.b-r.f,r.c-r.a)+'</tbody></table>'+
      '<p>Budget change less change in unspent funds = '+money(r.d,true)+'.</p>'+
      (r.name===r.prior?'':'<p>September name · '+escape(r.prior)+'</p>')+
      '<div class="links"><a href="'+pdf[0]+r.sep+'">September forecast · p. '+r.sep+' ↗</a><a href="'+pdf[1]+r.dec+'">Year end · p. '+r.dec+' ↗</a></div></td></tr>';
  }
  const wide = matchMedia('(max-width:785px)');
  const narrow = matchMedia('(max-width:580px)');
  const spans = () => document.querySelectorAll('.detail>td').forEach(cell=>cell.colSpan=narrow.matches?2:wide.matches?3:5);
  wide.addEventListener('change',spans);
  narrow.addEventListener('change',spans);
  let current = [];
const target=el('target'), percent=el('percent');
  function plans(group,gross,sorted){
    const p=Number(percent.value);
    const dollars=Math.ceil(p*gross/100);
    el('required').textContent='Cover at least '+money(dollars)+' across the '+group.length+' programs. Choose a ranking to load the shortest list that meets the target in that order.';
    for (const button of el('options').querySelectorAll('button')) {
      const key=button.dataset.rule;
      let covered=0,n=0;
      for(const row of sorted(key)){
        covered+=row.gap;
        n++;
        if(covered>=dollars)break;
      }
      button.dataset.size=String(n);
      button.querySelector('b').textContent=n+(n===1?' review':' reviews');
      button.setAttribute('aria-pressed',String(order.value===key && current.length===n));
    }
  }
  target.hidden=false;
  function applyTarget(){
    update();
    const chosen=el('options').querySelector('button[data-rule="'+order.value+'"]');
    count.value=chosen.dataset.size;
    update();
  }
  percent.addEventListener('change',applyTarget);
  el('options').addEventListener('click',e=>{
    const button=e.target.closest('button');
    if(!button)return;
    order.value=button.dataset.rule;
    count.value=button.dataset.size;
    update();
  });
  function reveal(){
    if(location.hash==='#target'){target.open=true;applyTarget()}
  }
  window.addEventListener('hashchange',reveal);
  function update(){
    const isAll = scope.value==='All';
    const group = rows.filter(r=>isAll || r.name!=='Transportation Services');
    const n = Math.min(Number(count.value)||5,group.length);
    count.lastElementChild.disabled = !isAll;
    count.value=String(n);
    const sorted = k => [...group].sort((a,b)=>b[k]-a[k]||a.name.localeCompare(b.name,'en-CA'));
    const rank = k => sorted(k).slice(0,n);
    current = rank(order.value);
    const gross = sum(group,r=>r.gap);
    plans(group,gross,sorted);
    const selected = sum(current,r=>r.gap);
    const pos = sum(group,r=>Math.max(r.d,0));
    const neg = sum(group,r=>Math.min(r.d,0));
    el('caption').textContent = isAll?'All 38 programs':'Excluding Transportation Services';
    for(const [id,x] of Object.entries({over:pos,under:neg,net:pos+neg,gross}))el(id).textContent=money(x,id!=='gross');
    const percent = (100*selected/gross).toFixed(1);
    const near = selected < gross && percent==='100.0';
    el('summary').textContent=near?'These '+n+' programs account for all but '+money(gross-selected)+' of the '+mm(gross)+' in absolute differences.':
      (n===1?'This program accounts':('These '+n+' programs account'))+' for '+(selected===gross?'all '+mm(gross):mm(selected)+' of the '+mm(gross))+' in absolute differences.';
    el('coverage').textContent=near?'>99.9%':percent+'%';
    el('fill').style.width=100*selected/gross+'%';
    const compare = order.value==='gap'?'budget':'gap';
    const alt=sum(rank(compare),r=>r.gap);
    const diff=Math.abs(alt-selected);
    const extra=money(diff);
    el('other').textContent=diff===0?'This list covers the same dollar amount as ranking by '+(compare==='gap'?'absolute forecast difference.':'September budget.'):
      (compare==='gap'?'Ranking by absolute forecast difference would cover ':'Ranking by September budget would cover ')+money(alt)+', '+extra+(alt<selected?' less':' more')+' than the current list.';
    const max = Math.max(...group.map(r=>r.gap));
    const decimal = n => (n/1e6).toLocaleString('en-CA',{minimumFractionDigits:1,maximumFractionDigits:1});
    el('rows').innerHTML=current.map((r,i)=>{
      const d=r.gap>0 && r.gap<50000 ? (r.d<0?'−':'+')+(r.gap/1e6).toFixed(3) : small(r.d);
      const reason=order.value==='gap'?'':'<small>'+(order.value==='budget'?'September budget '+money(r.b):'Change in unspent '+money((r.c-r.a)-(r.b-r.f),true))+'</small>';
      return '<tr class="item"><th scope="row"><button type="button" aria-controls="detail'+i+'" aria-expanded="false">'+escape(r.name)+'</button>'+reason+'</th>'+
        '<td class="amount">'+decimal(r.f)+'</td><td class="amount">'+decimal(r.a)+'</td>'+
        '<td class="delta">'+d+'</td><td class="plot" aria-hidden="true"><i class="'+(r.d<0?'left':'right')+'" style="width:'+50*r.gap/max+'%"></i></td></tr>'+breakdown(r,i);
    }).join('');
    spans();
  }
  el('rows').addEventListener('click',e=>{
    const btn=e.target.closest('button');
    if(!btn)return;
    const detail=el(btn.getAttribute('aria-controls'));
    detail.hidden=!detail.hidden;
    btn.setAttribute('aria-expanded',String(!detail.hidden));
  });
  el('download').addEventListener('click',()=>{
    const data=[['Program','September label','September budget CAD','Forecast CAD','Final budget CAD','Actual CAD','Actual less forecast CAD','Absolute difference CAD','Budget change CAD','Change in unspent CAD','September source','Year-end source','Rank','Ranked by','Group']];
    current.forEach((r,i)=>data.push([r.name,r.prior,r.b,r.f,r.c,r.a,r.d,r.gap,r.c-r.b,r.c-r.a-r.b+r.f,pdf[0]+r.sep,pdf[1]+r.dec,i+1,order.selectedOptions[0].text,scope.selectedOptions[0].text]));
    const csv=data.map(row=>row.map(x=>typeof x==='number'?String(x):'"'+x.replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
    a.download='Toronto-2025-'+scope.value+'-'+order.value+'-'+current.length+'.csv';
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  });
  for(const node of [scope,order])node.addEventListener('change',()=>{
    if(target.open && el('options').querySelector('[aria-pressed=true]'))applyTarget();
    else update();
  });
  count.addEventListener('change',update);
  el('reset').addEventListener('click',()=>{scope.value='Other';order.value='gap';count.value='5';percent.value='80';target.open=false;update()});
  window.addEventListener('pageshow',update);
  update();
  reveal();
  document.querySelectorAll('.pick,.actions').forEach(x=>x.hidden=false);
})();
