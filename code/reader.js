(() => {
  if (location.protocol === 'file:') {
    for (const link of document.links) {
      if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
    }
  }
  const picker = document.getElementById('which');
  const panels = Array.from(document.querySelectorAll('.study'));
  const contents = Array.from(document.querySelectorAll('[data-study]'));
  const links = Array.from(document.querySelectorAll('[data-choice]'));
  const pages = Array.from(document.querySelectorAll('[data-fragment]'));
  const byKey = new Map(pages.map(page => [page.dataset.fragment, page]));
  const title = document.title;
  const local = location.href.startsWith('about:srcdoc');
  function mark(item, current) {
    if (current) item.setAttribute('aria-current', 'true');
    else item.removeAttribute('aria-current');
  }
  function display(key, move) {
    const active = byKey.get(key) || pages[0];
    const section = active.closest('.study');
    panels.forEach(panel => panel.hidden = panel !== section);
    pages.forEach(page => page.hidden = page !== active);
    contents.forEach(link => mark(link, link.dataset.study === section.id));
    links.forEach(link => mark(link, link.dataset.choice === active.dataset.fragment));
    picker.value = section.id;
    document.title = key ? section.getAttribute('aria-label') + ' · ' + title : title;
    if (move === 'project') {
      if (window.scrollY > 0) window.scrollTo(0, 0);
      section.querySelector('h2').focus({preventScroll:true});
    } else if (move === 'example' && section.querySelector('.choices').getBoundingClientRect().top < 0) {
      section.scrollIntoView({block:'start'});
    }
  }
  function choose(key, move) {
    if (!local && location.hash !== '#' + key) {
      try {
        history[move === 'project' ? 'pushState' : 'replaceState'](null, '', '#' + key);
      } catch {
        location.hash = key;
      }
    }
    display(key, move);
    if (local) document.dispatchEvent(new CustomEvent('examplechange', {detail:key}));
  }
  for (const a of [...contents, ...links]) {
    a.addEventListener('click', e => {
      if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      choose(a.dataset.study || a.dataset.choice, a.dataset.study ? 'project' : 'example');
    });
  }
  picker.onchange = () => choose(picker.value, 'project');
  function fromLocation() {
    const key = location.hash.slice(1);
    if (!key || byKey.has(key)) display(key);
  }
  window.addEventListener('hashchange', fromLocation);
  document.addEventListener('openexample', e => display(e.detail));
  document.body.classList.add('enhanced');
  picker.parentElement.hidden = false;
  display(location.hash.slice(1));
})();
