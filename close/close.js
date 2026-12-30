'use strict';
// Amounts are integer cents. A match by itself consumes no receipts.
function matchInvoice(accepted,billed,price,reused,request,fault='normal') {
  const prior=40, rate=12000, ordered=100;
  const available=accepted-prior;
  const flags=[Number(reused),+(billed>ordered-prior),+(billed>available),+(price!==rate)];
  if(fault==='duplicate')flags[0]=0;
  if(fault==='receipt')flags[2]=0;
  if(fault==='tolerance'&&Math.abs(price-rate)<=1)flags[3]=0;
  const held=flags.some(Boolean);
  const posted=!held && request ? billed : 0;
  const state=held?'Hold':posted?'Posted':'Matched';
  const january=posted?'Posted in December':flags[0]||flags[1]||flags[3]?'Hold':'Matched';
  return {state,flags,available,invoice:billed*price,newAP:posted*price,
    accrual:Math.max(0,available-posted-(fault==='release'&&state==='Matched'?billed:0))*rate,expense:accepted*rate,january,posted};
}
{
  const el=id=>document.getElementById(id);
  const put=(id,val)=>el(id).textContent=val;
  const cases=JSON.parse(el('vectors').textContent);
  const buttons=[...document.querySelectorAll('[data-test]')];
  const cash=n=>'$'+(n/100).toLocaleString('en-CA',{minimumFractionDigits:n%100?2:0,maximumFractionDigits:2});
  const visits=n=>n+' visit'+(n===1?'':'s');
  let journal=[];
  function ledger(ap,accrual) {
    journal=[['Date','Source','Account','Debit_CAD','Credit_CAD']];
    const body=el('pairs');body.replaceChildren();
    function entry(date,label,debit,credit,n) {
      if(!n)return;
      const h=document.createElement('th'); h.colSpan=3; h.scope='row';
      h.textContent=(date.startsWith('2026')?'Dec '+date.slice(-2):'Jan 1')+' · '+label;
      body.insertRow().append(h);
      for(const [name,d,c] of [[debit,n,0],[credit,0,n]]){
        const row=body.insertRow();
        for(const s of [name,d?cash(d).slice(1):'—',c?cash(c).slice(1):'—'])row.insertCell().textContent=s;
        journal.push([date,label,name,(d/100).toFixed(2),(c/100).toFixed(2)]);
      }
    }
    entry('2026-12-15','V-411','Maintenance expense','Accounts payable',480000);
    entry('2026-12-31','V-812','Maintenance expense','Accounts payable',ap);
    entry('2026-12-31','Accrual','Maintenance expense','Accrued liabilities',accrual);
    entry('2027-01-01','Reversal','Accrued liabilities','Maintenance expense',accrual);
  }
  function update(){
    const a=+el('accepted').value,b=el('billed').valueAsNumber,p=+el('price').value;
    const d=+el('ref').value,request=+el('post').checked,open=100-a;
    const valid=Number.isInteger(b)&&b>=1&&b<=100;
    el('billed').setAttribute('aria-invalid',String(!valid));
    el('error').hidden=valid;
    for(const btn of buttons){
      const is=cases[+btn.dataset.test].slice(2,7).every((n,i)=>n===[a,b,p,d,request][i]);
      btn.setAttribute('aria-pressed',String(is));
    }
    put('count',a);
    put('available',a+' accepted − 40 already posted = '+(a-40)+' available to bill.');
    el('journal').disabled=!valid;
    if(!valid){
      put('status','Check quantity');put('reason','Enter 1 to 100 whole visits on the invoice.');
      for(const id of ['bill','nPosted','ap','nAccrue','accrual','nOpen','openValue','cost','equation','jan'])put(id,'—');
      put('bridge','Enter a valid invoice quantity to see the entries.');put('summary','Invoice quantity needed.');
      el('filed').style.width=el('owing').style.width='0%';el('pairs').replaceChildren();journal=[];return;
    }
    const r=matchInvoice(a,b,p,d,request);
    const [duplicate,over,short,wrong]=r.flags;
    const reasons=[];
    if(duplicate)reasons.push('Accounts payable has already posted V-411 for this contractor. Check the invoice number.');
    if(over)reasons.push('The order has only 60 unbilled visits. Purchasing needs to review the quantity.');
    if(short)reasons.push('The contractor billed for '+visits(b)+'. After the first invoice, signed receipts cover only '+visits(r.available)+'. Ask Facilities to check the records or request a corrected bill.');
    if(wrong)reasons.push('The bill shows '+cash(p)+' per visit. Purchasing agreed to $120.00. Request a correction.');
    if(r.state==='Matched')reasons.push('The invoice matches the order and signed receipts. Until Accounting posts it, the accrual still covers '+visits(r.available)+'.');
    if(r.posted)reasons.push('The new invoice adds '+cash(r.newAP)+' to payables. '+(r.accrual?'Accrue the remaining '+visits(r.available-r.posted)+'.':'Every accepted visit is now in payables.'));
    put('status',r.state==='Hold'?'Hold invoice':r.state==='Matched'?'Matched':'Posted');
    put('bill',cash(r.invoice));put('reason',reasons.join(' '));
    const posted=40+r.posted;
    el('filed').style.width=posted+'%';el('owing').style.width=(a-posted)+'%';
    put('nPosted',posted);put('ap',cash(480000+r.newAP));
    put('nAccrue',a-posted);put('accrual',cash(r.accrual));
    put('nOpen',open);put('openValue',cash(open*12000));put('cost',cash(r.expense));
    put('equation',a+' accepted visits × $120 per visit');
    put('summary',r.state+' · Accrue '+cash(r.accrual)+' · Expense '+cash(r.expense));
    const prior='The first invoice put $4,800 in payables. ';
    const extra=r.newAP?'The new posting adds '+cash(r.newAP)+'. ':'';
    put('bridge',prior+extra+(r.accrual?'I’d accrue '+cash(r.accrual)+' for '+visits(a-posted)+' completed in December and reverse that entry on January 1.':'Every December visit is in payables. There’s no accrual to reverse.'));
    const remaining=open?'On January 3, Facilities signs off on the last '+visits(open)+'. ':'All 100 visits were complete in December. ';
    let later;
    if(r.january==='Hold')later='The bill stays on hold. '+(duplicate?'The repeated number still needs review. ':'')+(over?'The quantity still exceeds the order. ':'')+(wrong?'The price still differs from the order.':'');
    else if(r.posted)later='The invoice was already posted. Posting it again would double count '+cash(r.newAP)+'.';
    else later='The '+cash(r.invoice)+' bill '+(short?'now matches':'still matches')+'. '+(b===60?'Posting it in January would leave '+cash(open*12000)+' of January expense'+(r.accrual?' after the reversal.':'.'):'A posting would still leave '+visits(60-b)+' to reconcile at the next close.');
    put('jan',remaining+later);
    ledger(r.newAP,r.accrual);
  }
  function apply(i){
    const [a,b,p,d,q]=cases[i].slice(2,7);
    for(const [id,n] of Object.entries({accepted:a,billed:b,price:p,ref:d}))el(id).value=n;
    el('post').checked=!!q;update();
  }
  for(const id of ['accepted','billed','price','ref','post'])el(id).addEventListener('input',update);
  for(const btn of buttons)btn.onclick=()=>apply(+btn.dataset.test);
  el('reset').onclick=()=>apply(0);
  el('journal').onclick=()=>{
    if(journal.length<2)return;
    const url=URL.createObjectURL(new Blob([journal.map(row=>row.join(',')).join('\r\n')+'\r\n'],{type:'text/csv'}));
    const a=document.createElement('a');a.href=url;a.download='December-journal.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
  };
  cases.forEach((t,i)=>{
    const row=el('rows').insertRow();
    const th=document.createElement('th'),button=document.createElement('button');
    button.textContent=t[0]+' · '+t[1];
    button.onclick=()=>{apply(i);el('match').focus({preventScroll:true});el('match').scrollIntoView();};
    th.scope='row';th.append(button);row.append(th);
    for(const v of [t[7],cash(t[8]*100),'—'])row.insertCell().textContent=v;
  });
  // Faults are injected only in the test runner. The invoice and journal
  // above always follow the original purchasing policy.
  const fault=el('simulation');
  let evidence=[];
  function runTests(){
    const rows=[];
    const failures=[];
    const scenario=fault.options[fault.selectedIndex].text;
    for(const [i,t] of cases.entries()){
      const [id,name,a,b,p,d,q,state,accrual,jan]=t;
      const r=matchInvoice(a,b,p,d,q,fault.value);
      const expectedExpense=a*12000;
      const expectedAP=expectedExpense-480000-accrual*100;
      const gap=480000+r.newAP+r.accrual-r.expense;
      const differences=[];
      if(r.state!==state)differences.push('December status');
      if(r.newAP!==expectedAP)differences.push('payables');
      if(r.accrual!==accrual*100)differences.push('accrual');
      if(r.expense!==expectedExpense)differences.push('expense');
      if(r.january!==jan)differences.push('January status');
      if(gap!==0)differences.push('liability balance');
      const ok=!differences.length;
      const result=el('rows').rows[i].cells[3];
      result.textContent=ok?'Pass':'Fail';result.classList.toggle('failed',!ok);
      if(!ok)failures.push(id);
      rows.push([scenario,id,name,a,b,(p/100).toFixed(2),d?'V-411':'V-812',q?'Yes':'No',
        state,r.state,expectedAP/100,r.newAP/100,accrual,r.accrual/100,expectedExpense/100,r.expense/100,
        jan,r.january,gap/100,differences.join(' / '),result.textContent]);
    }
    evidence=rows;
    put('verdict',(cases.length-failures.length)+' of '+cases.length+' passed');
    const why={
      normal:'The December entries reconcile to accepted work. Each bill also has the expected January status.',
      receipt:'Without the receipt check, the original bill posts all 60 visits. Only 30 more visits had been accepted. Payables rise by $3,600 too much.',
      duplicate:'The repeated invoice passes in T08. T12 still fails the price and receipt checks, so the other controls mask this defect.',
      release:'In T02, matching the bill releases $3,600 before it reaches payables. The recorded liabilities fall $3,600 short of the expense.',
      tolerance:'A one-cent price difference slips through in either direction. T12 still has other reasons for a hold.'
    };
    put('diagnosis',(failures.length?'Failed tests: '+failures.join(', ')+'. ':'')+
      (fault.value==='normal'&&failures.length?'Review the differences in the results file.':why[fault.value]));
    el('results').hidden=false;
    put('run','Run again');
  }
  el('run').onclick=runTests;
  fault.onchange=runTests;
  el('results').onclick=()=>{
    const header='Scenario,ID,Test,Accepted,Billed,Unit_CAD,Reference,Request_post,Expected_status,Actual_status,Expected_added_AP,Actual_added_AP,Expected_accrual,Actual_accrual,Expected_expense,Actual_expense,Expected_January,Actual_January,Liabilities_less_expense,Exceptions,Result';
    const lines=evidence.map(row=>row.map(v=>typeof v==='string'?'"'+v.replaceAll('"','""')+'"':v).join(','));
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([[header,...lines].join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
    a.download='Invoice-tests-'+fault.value+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
  apply(0);
  // Back can restore form values without firing input or change.
  window.addEventListener('pageshow',()=>{update();if(evidence.length||fault.value!=='normal')runTests()});
}
