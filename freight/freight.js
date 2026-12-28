(() => {
  const node = id => document.getElementById(id);
  const data = JSON.parse(node('rail-data').textContent);
  const group = node('group');
  const years = Array.from(document.querySelectorAll('[data-year]'));
  const steps = Array.from(document.querySelectorAll('.step'));
  const drivers = ['Carloads', 'Commodity mix', 'Ton-miles per carload', 'Revenue per ton-mile'];
  const fmt = (n, places = 0) => Math.abs(n).toLocaleString('en-CA', {
    minimumFractionDigits: places, maximumFractionDigits: places
  });
  const sign = x => Math.abs(x) < 0.0000001 ? '' : x < 0 ? '−' : '+';
  const amount = v => '$' + fmt(v,1) + ' million';
  let year = 2024;

  function stats(y, g) {
    const [r, c, m] = g ? data[y][g] : [data[y][0][0], ...data[y][0].slice(3)];
    return [fmt(c), fmt(m), fmt(m * 1000 / c), '$' + fmt(r * 1000 / c),
      fmt(r * 100 / m,3) + '¢', fmt(r)];
  }

  function line(y, g) {
    const [r,c,m] = data[y-1][g];
    const [s,d,n] = data[y][g];
    const count = r * data[y][0][3] / data[y-1][0][3];
    const mix = r * d / c;
    const traffic = r * n / m;
    return [count - r, mix - count, traffic - mix, s - traffic, s - r];
  }

  function compare(y, g) {
    const sums = [0,0,0,0,0];
    for (let i = 1; i <= 7; i++) {
      if (!g || i === g) line(y,i).forEach((value,j) => {sums[j] += value;});
    }
    return sums;
  }

  function draw(values) {
    const level = [0];
    for (const v of values.slice(0,4)) level.push(level.at(-1) + v);
    const low = Math.min(...level), high = Math.max(...level);
    const width = high - low || 1;
    const position = n => (n-low)*100/width + '%';
    node('steps').style.setProperty('--zero', position(0));
    steps.forEach((step,i) => {
      const v = values[i], start = i === 4 ? 0 : level[i];
      const bar = step.querySelector('i');
      step.classList.toggle('down', v < 0);
      bar.style.left = position(Math.min(start, start + v));
      bar.style.width = Math.abs(v) * 100 / width + '%';
      step.querySelector('b').style.left = position(start + v);
      step.querySelector('strong').textContent = sign(v) + fmt(v,1);
    });
  }

  function update() {
    const g = Number(group.value);
    const name = group.options[g].text;
    years.forEach(btn => btn.setAttribute('aria-pressed',+btn.dataset.year === year));
    node('period').textContent = name + ' · ' + year + ' vs. ' + (year-1);
    node('prior').textContent = year - 1;
    node('latest').textContent = year;
    [year-1,year].forEach((y,j) => stats(y,g).forEach((v,i) => {
      node('stats').rows[i].cells[j+1].textContent = v;
    }));
    const effects = compare(year,g);
    draw(effects);
    node('pair').textContent = '· ' + year + ' vs. ' + (year-1);
    Array.from(node('lines').rows).forEach((row,index)=>{
      compare(year,(index+1)%8).forEach((x,j)=>{
        row.cells[j+1].textContent = sign(x) + fmt(x,1);
      });
    });
    const biggest = effects.slice(0,4).map((v,i)=>({i,v})).sort((a,b)=>Math.abs(b.v)-Math.abs(a.v))[0];
    const sentence = 'The change in ' + drivers[biggest.i].toLowerCase() + (biggest.v > 0 ? ' added ' : ' reduced revenue by ') + amount(biggest.v) + '.';
    const rest = effects[4]-biggest.v;
    node('caption').textContent = !g && year===2024
      ? 'The change in ton-miles per carload added $351.4 million. Lower revenue per ton-mile offset $101.1 million of that increase.'
      : sentence + ' The other three factors together ' + (rest>0?'added ':'subtracted ') + amount(rest) + '.';
    const other = data[year][0][1] - data[year-1][0][1];
    const total = data[year][0][2] - data[year-1][0][2];
    const verb = x => x > 0 ? 'rose' : 'fell';
    node('consolidated').textContent = g
      ? 'The mix and carload effects together show what the change in this group’s carloads was worth at its previous revenue per load.'
      : 'Other revenue ' + verb(other) + ' $' + fmt(other) + ' million. Total company revenue ' + verb(total) + ' $' + fmt(total) + ' million.';
  }
  years.forEach(btn=>btn.addEventListener('click',()=>{year = +btn.dataset.year; update();}));
  group.addEventListener('change',update);
  node('see').addEventListener('click',()=>{
    year = 2024;
    group.value = '6';
    update();
    group.focus({preventScroll:true});
    node('compare').scrollIntoView();
  });

  function plan() {
    const pct = Number(node('undo').value);
    const result = data[2024].slice(1).reduce((sum,[r,c,m],i)=>{
      const [,oldC,oldM] = data[2023][i+1];
      const revisedMiles = m + (oldM/oldC*c - m)*pct/100;
      return sum + revisedMiles * r/m;
    },0);
    const diff = result - data[2024][0][0], prior = result - data[2023][0][0];
    node('reversion').textContent = pct+'%';
    node('undo').setAttribute('aria-valuetext',pct+'% back toward 2023');
    node('scenario').textContent = '$'+fmt(result,1)+'M';
    node('effect').textContent = sign(diff)+'$'+fmt(diff,1)+'M';
    node('meaning').textContent = 'Freight revenue would be ' + amount(prior) + (prior < 0 ? ' below' : ' above') + ' 2023.';
  }
  node('undo').addEventListener('input',plan);
  window.addEventListener('pageshow',()=>{update();plan();});
  update();
  plan();
})();
