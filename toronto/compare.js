(() => {
  const el = id => document.getElementById(id);
  const rows = JSON.parse(el('figures').textContent);
  const buttons = document.querySelectorAll('[data-line]');
  const choice = el('program');
  const cell = (n, delta = false) => (n < 0 ? '−' : delta && n > 0 ? '+' : '') +
    Math.abs(n).toLocaleString('en-CA');
  const observations = [
    'The budget grew by $266.3 million. Spending came in $158.0 million above forecast, leaving $108.3 million more unspent than expected.',
    el('finding').textContent,
    'Housing spent $66.1 million more than forecast. Its budget went up even more, leaving an additional $25.7 million unspent.',
    'The TTC line came in $51.8 million below forecast. The city lists two subway extensions and Transit Studies separately.',
    'Toronto Water spent $26.2 million less than forecast. Its budget fell by $1.8 million.',
    'The library spent $26.0 million more than forecast and still had $5.1 million left in its revised budget.'
  ];
  function show(i) {
    const [name, b, f, c, a, sep, dec] = rows[i];
    choice.value = String(i);
    buttons.forEach(btn => btn.setAttribute('aria-pressed', btn.dataset.line === choice.value));
    el('title').textContent = i ? name : 'Citywide';
    const body = el('ledger').tBodies[0];
    [[b,c],[f,a],[b-f,c-a]].forEach(([before, after], j) => {
      const cells = body.rows[j].cells;
      cells[1].textContent = cell(before);
      cells[2].textContent = cell(after);
      cells[3].textContent = cell(after - before, true);
    });
    const share = (x, y) => (100 * x / y).toFixed(1) + '%';
    el('finding').textContent = observations[i] ||
      'The September forecast assumed spending of ' + share(f,b) +
      ' of the budget. Actual spending was ' + share(a,c) + ' of the year-end budget.';
    for (const [id, label, page] of [['sep','September',sep], ['dec','Year end',dec]]) {
      el(id).hash = 'page=' + page;
      el(id).textContent = label + ' · p. ' + page + ' ↗';
    }
  }
  buttons.forEach(btn => btn.addEventListener('click', () => show(Number(btn.dataset.line))));
  choice.addEventListener('change', () => show(Number(choice.value)));
  window.addEventListener('pageshow', () => show(Number(choice.value)));
})();

// Test only copies of the 38 programs. The citywide line has a separate rounding difference.
(() => {
  const get = id => document.getElementById(id);
  const input = get('change');
  const originals = JSON.parse(get('figures').textContent).slice(1).map(([name,,,budget,amount])=>({name,budget,amount}));
  const originalNames = new Set(originals.map(r => r.name));
  const sum = (rows, field) => rows.reduce((s,r)=>s+r[field],0);
  const dollars = n => n == null ? 'Missing' : '$'+n.toLocaleString('en-CA');
  const fire='Toronto Fire Services', transport='Transportation Services', water='Toronto Water';
  function validate(rows){
    const names = rows.map(r=>r.name);
    if(names.length!==38 || names.some(s=>!s.trim()) || new Set(names).size!==38) return 'Duplicate name';
    if(rows.some(r=>!Number.isSafeInteger(r.budget)||!Number.isSafeInteger(r.amount))) return 'Missing amount';
    if(sum(rows,'budget')!==6695842880 || sum(rows,'amount')!==5603384441) return 'Wrong total';
    if(names.some(name=>!originalNames.has(name))) return 'Unmatched name';
    return '';
  }
  const notes = {
    transfer:'Transportation is $1 million too low and Water is $1 million too high. The total stays the same.',
    total:'A single dollar changes the sum of the 38 rows. I’d stop the refresh and check Transportation against the year-end report.',
    blank:'A missing figure isn’t zero. I’d check the source before calculating the total.',
    duplicate:'There are still 38 rows, but only 37 distinct names. A join could count Toronto Water twice and omit Fire Services.',
    unknown:'All 38 names are distinct, but “Fire Dept” has no September match. I’d verify the name before updating the mapping.',
    original:'All 38 programs match. The rows add up to $1 more than the city’s printed total, just as they do in the source.'
  };
  function test(){
    const rows=originals.map(r=>({...r}));
    const pick=name=>rows.find(r=>r.name===name);
    const mode=input.value;
    const rename=mode==='unknown'||mode==='duplicate';
    if(mode==='transfer'){pick(transport).amount-=1000000;pick(water).amount+=1000000}
    if(mode==='total')pick(transport).amount++;
    if(mode==='blank')pick(transport).amount=null;
    if(rename)pick(fire).name=mode==='duplicate'?water:'Fire Dept';
    const problem=validate(rows);
    const changes=rows.filter((r,i)=>r.name!==originals[i].name || r.amount!==originals[i].amount || r.budget!==originals[i].budget);
    const table=get('trial-rows');
    table.replaceChildren();
    function line(title,before,after){
      const row=table.insertRow();
      const th=document.createElement('th');
      th.scope='row';th.textContent=title;row.append(th);
      row.insertCell().textContent=before;
      const cell=row.insertCell();
      cell.textContent=after;
      if(before!==after)cell.className='issue';
    }
    get('trial-caption').textContent=rename?'Year-end program names':'Year-end spending · CAD';
    if(rename){
      const names=rows.map(r=>r.name);
      line('Fire services row',fire,rows[originals.findIndex(r=>r.name===fire)].name);
      line('Water row',water,water);
      line('Distinct names',38,new Set(names).size);
    }else{
      for(const name of [transport,water])line(name,dollars(originals.find(r=>r.name===name).amount),dollars(pick(name).amount));
      line('All 38 programs',dollars(sum(originals,'amount')),mode==='blank'?'Incomplete':dollars(sum(rows,'amount')));
    }
    const query=get('trial-query'), reference=get('trial-source');
    query.textContent=problem?'Stop · '+problem:'Pass';
    query.classList.toggle('issue',!!problem);
    reference.textContent=changes.length?changes.length+(changes.length===1?' difference':' differences'):'All 38 match';
    reference.classList.toggle('issue',!!changes.length);
    get('trial-note').textContent=notes[mode];
  }
  get('try-check').hidden=false;
  input.addEventListener('change',test);
  window.addEventListener('pageshow',test);
  test();
})();
