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
