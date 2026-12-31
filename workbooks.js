// Selected formulas and saved results at the workbooks’ original settings.
(() => {
  if (typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;
  const models = {
  "close": {
    "title": "Month-end invoice matching",
    "tab": "Close",
    "scope": "December 31 · Fictional case · CAD",
    "caption": "The invoice covers 60 visits, but signed receipts support only 30 more. I’d hold the invoice and accrue the cost of the work already done.",
    "rows": [
      {
        "cell": "F19",
        "label": "Visits available to bill",
        "note": "Of the 70 visits accepted, 40 were already on the books.",
        "value": "30",
        "formula": "=IF(C18=\"Valid\",C19-C9,\"n.a.\")"
      },
      {
        "cell": "F17",
        "label": "Receipt check",
        "note": "The supplier billed 60 visits. Receipts support only 30 more.",
        "value": "Hold",
        "formula": "=IF(C18=\"Valid\",IF(C14>F19,\"Hold\",\"Clear\"),\"n.a.\")"
      },
      {
        "cell": "F10",
        "label": "Year-end accrual",
        "note": "The 30 visits cost $120 each. Nothing from the new invoice has posted.",
        "value": "$3,600",
        "formula": "=IF(C18=\"Valid\",F19*C8-F9,\"n.a.\")"
      },
      {
        "cell": "C26",
        "label": "December expense",
        "note": "The $4,800 already posted and the $3,600 accrual cover all 70 visits.",
        "value": "$8,400",
        "formula": "=IF(C18=\"Valid\",SUM(C23:C25),\"n.a.\")"
      }
    ]
  },
  "orillia": {
    "title": "Orillia’s landfill liability",
    "tab": "Orillia",
    "scope": "2023 restatement · CAD",
    "caption": "The landfill obligation rose by $7,008,235. The city also increased the value of its capital assets, so accumulated surplus fell by only $447,302.",
    "rows": [
      {
        "cell": "E17",
        "label": "Restated net financial assets",
        "note": "Subtract the $7,008,235 liability increase from the original $150,335,583.",
        "value": "$143,327,348",
        "formula": "=SUM(C17:D17)"
      },
      {
        "cell": "D18",
        "label": "Additional expense",
        "note": "The increase in the obligation exceeded the $6,560,933 added to capital assets.",
        "value": "$447,302",
        "formula": "=D16-D15"
      },
      {
        "cell": "E20",
        "label": "Restated accumulated surplus",
        "note": "The expense reduced the original $598,392,422 surplus by $447,302.",
        "value": "$597,945,120",
        "formula": "=SUM(C20:D20)"
      },
      {
        "cell": "F9",
        "label": "Difference from the city’s figure",
        "note": "Using the restated balance gives a 2024 increase of $13,235,346 in net financial assets. That matches the city’s figure.",
        "value": "$0",
        "formula": "=E9-$C$32"
      }
    ]
  },
  "bridge": {
    "title": "Hamilton’s opening balance",
    "tab": "Bridge",
    "scope": "2023 net financial assets · CAD",
    "caption": "Comparing year-end balances suggests a $206.1 million decrease. Hamilton reported a $51.7 million increase. The difference comes from the opening balance.",
    "rows": [
      {
        "cell": "C12",
        "label": "Difference between the two changes",
        "note": "The change between year ends was −$206,129,378. The reported increase was $51,703,637.",
        "value": "−$257,833,015",
        "formula": "=IF($C$5=0,\"\",ROUND(C10-C11,2))"
      },
      {
        "cell": "C23",
        "label": "Opening balance less prior close",
        "note": "The year opened at $41,622,008, well below the previous closing balance of $299,455,023.",
        "value": "−$257,833,015",
        "formula": "=IF($C$5=0,\"\",C17-C16)"
      },
      {
        "cell": "C27",
        "label": "Total adjustments",
        "note": "The opening balance accounts for the entire gap. The four other adjustments are zero.",
        "value": "−$257,833,015",
        "formula": "=IF($C$5=0,\"\",ROUND(SUM(C22:C26),2))"
      },
      {
        "cell": "C28",
        "label": "Unexplained difference",
        "note": "The adjustments reconcile the two measures of change.",
        "value": "$0",
        "formula": "=IF($C$5=0,\"\",ROUND(C12-C27,2))"
      }
    ]
  },
  "loblaw": {
    "title": "Loblaw’s retail gross margin",
    "tab": "Margin",
    "scope": "Fourth quarter · 2025 vs. 2024",
    "caption": "Loblaw reported 13 weeks of sales in the quarter, compared with 12 a year earlier. Using its estimate for two equal periods reverses the direction of the change.",
    "rows": [
      {
        "cell": "F29",
        "label": "Margin in the extra week",
        "note": "Sales of $1,138 million generated $317 million of gross profit.",
        "value": "27.86%",
        "formula": "=IFERROR(E29/D29,\"n.a.\")"
      },
      {
        "cell": "G11",
        "label": "Reported change",
        "note": "The 13-week margin was 30.81%, down from 30.93% a year earlier. One basis point is 0.01 percentage points.",
        "value": "−11.9 bp",
        "formula": "=IFERROR((F11-$F$10)*10000,\"n.a.\")"
      },
      {
        "cell": "G12",
        "label": "Scaling both figures to 12 weeks",
        "note": "Prorating sales and gross profit by the same factor leaves the margin unchanged.",
        "value": "−11.9 bp",
        "formula": "=IFERROR((F12-$F$10)*10000,\"n.a.\")"
      },
      {
        "cell": "G13",
        "label": "Using Loblaw’s 12-week estimate",
        "note": "The extra week had a lower margin. Removing it raises the 2025 margin to 31.03%, above the prior year.",
        "value": "+10.2 bp",
        "formula": "=IFERROR((F13-$F$10)*10000,\"n.a.\")"
      }
    ]
  },
  "toronto": {
    "title": "Toronto’s capital budget",
    "tab": "Review",
    "scope": "2025 · Five program reviews · CAD",
    "caption": "I set Transportation Services aside and ranked the other 37 programs two ways. Only one of the five selections changes, but it puts another $13 million of variance under review.",
    "rows": [
      {
        "cell": "C13",
        "label": "Total absolute variance",
        "note": "Add the size of each difference between spending and forecast. Amounts above and below forecast both count.",
        "value": "$325,571,543",
        "formula": "=SUMIFS(Rankings!G11:G48,Rankings!H11:H48,\">0\")"
      },
      {
        "cell": "D12",
        "label": "Coverage by budget size",
        "note": "The five largest September budgets account for $181,667,296 of the total.",
        "value": "55.8%",
        "formula": "=IF($D$5<>\"\",\"\",IFERROR(C12/$C$13,\"n.a.\"))"
      },
      {
        "cell": "D11",
        "label": "Coverage by variance size",
        "note": "Selecting the five largest absolute variances covers $194,625,808.",
        "value": "59.8%",
        "formula": "=IF($D$5<>\"\",\"\",IFERROR(C11/$C$13,\"n.a.\"))"
      },
      {
        "cell": "C15",
        "label": "Additional variance covered",
        "note": "Toronto Public Library takes the place of Corporate Real Estate Management on the list.",
        "value": "$12,958,512",
        "formula": "=IF($D$5<>\"\",\"\",C11-C12)"
      }
    ]
  },
  "bc": {
    "title": "B.C. capital estimates",
    "tab": "Summary",
    "scope": "Budget 2016 to Budget 2026 · CAD millions",
    "caption": "I compared consecutive financial reports to separate changes to existing estimates from changes in which projects the province listed.",
    "rows": [
      {
        "cell": "I18",
        "label": "Increase in estimated cost",
        "note": "The opening total was $26,854 million. The closing total was $84,725 million.",
        "value": "$57,871",
        "formula": "=SUM(I8:I17)"
      },
      {
        "cell": "D18",
        "label": "Net revisions",
        "note": "Each revision compares estimates for a project listed in two consecutive reports.",
        "value": "$16,948",
        "formula": "=SUM(D8:D17)"
      },
      {
        "cell": "C22",
        "label": "Additions less removals",
        "note": "Additions of $67,326 million less removals of $26,403 million account for the rest.",
        "value": "$40,923",
        "formula": "=SUM(E18:F18)"
      },
      {
        "cell": "D21",
        "label": "Share due to revisions",
        "note": "Divide the $16,948 million in net revisions by the $57,871 million increase.",
        "value": "29.3%",
        "formula": "=IFERROR(C21/$I$18,\"n.a.\")"
      }
    ]
  }
};
  const gallery = document.querySelector('#skills');
  const links = [...document.querySelectorAll('a[data-model]')];
  const box = document.createElement('dialog');
  box.id = 'sheet-preview';
  box.setAttribute('aria-labelledby','sheet-title');
  box.innerHTML = '<div class="sheet-head">'+
    '<div class="sheet-row"><button id="results" type="button">← Back to results</button><span id="sheet-context"></span>'+
    '<button id="exit-preview" type="button">Close <span aria-hidden="true">×</span></button></div>'+
    '<div class="sheet-row sheet-name"><h2 id="sheet-title" tabindex="-1" autofocus></h2><span id="sheet-file"></span></div>'+
    '<div class="sheet-row sheet-tabs" role="group" aria-label="Excel preview">'+
    '<button id="sheet-view" type="button" aria-controls="sheet-window">Worksheet</button>'+
    '<button id="sheet-steps" type="button" aria-controls="sheet-math">Key calculations</button>'+
    '<button id="zoom-sheet" type="button" aria-controls="sheet-window">Zoom in</button></div></div>'+
    '<div id="sheet-window" tabindex="0" role="region" aria-label="Worksheet preview">'+
    '<img id="sheet-image" alt=""><p id="sheet-failed" hidden>Worksheet image unavailable. The calculations and Excel file are still available.</p></div>'+
    '<p id="sheet-caption"></p>'+
    '<div id="sheet-math" hidden tabindex="0" role="region" aria-label="Formulas and saved results"><div id="sheet-info"></div><ol></ol></div>';
  document.body.append(box);
  const find = selector => box.querySelector(selector);
  const back = find('#results'), exit = find('#exit-preview'), title = find('#sheet-title');
  const image = find('#sheet-image'), frame = find('#sheet-window'), zoom = find('#zoom-sheet');
  const math = find('#sheet-math'), caption = find('#sheet-caption'), file = find('#sheet-file');
  const sheetButton = find('#sheet-view'), mathButton = find('#sheet-steps');
  let caller, src, address, previous, nested;
  const http = /^https?:$/.test(location.protocol);
  function replaceHash(hash) {
    if (http && location.hash !== hash) {
      try { history.replaceState(history.state, '', location.pathname + location.search + hash); } catch {}
    }
  }
  function element(tag, text){
    const item = document.createElement(tag);
    item.textContent = text;
    return item;
  }
  function renderSteps(model) {
    find('#sheet-info').replaceChildren(element('b', model.tab + ' worksheet'),element('span',model.scope));
    const list = find('ol');
    list.replaceChildren();
    for (const row of model.rows) {
      const li = document.createElement('li');
      li.append(element('span',row.cell),element('b',row.label),element('strong',row.value),
        element('p',row.note),element('code',row.formula));
      list.append(li);
    }
  }
  function scale(large) {
    frame.classList.toggle('enlarged',large);
    zoom.textContent = large ? 'Fit to width' : 'Zoom in';
    frame.scrollTo(0,0);
  }
  function toggleZoom(event) {
    const large = !frame.classList.contains('enlarged');
    const spot = event.target === image ? [event.offsetX / image.width,event.offsetY / image.height] : null;
    scale(large);
    if (large && spot) frame.scrollTo(image.width * spot[0] - frame.clientWidth/2,image.height * spot[1] - frame.clientHeight/2);
    if (large && !spot) frame.focus({preventScroll:true});
  }
  function showSheet(show) {
    sheetButton.setAttribute('aria-pressed',show);
    mathButton.setAttribute('aria-pressed',!show);
    frame.hidden = caption.hidden = !show;
    zoom.hidden = !show || image.hidden;
    math.hidden = show;
    if (show && !image.hasAttribute('src')) image.src = src;
  }
  function open(model, trigger, link, preview, deepLink) {
    if (box.open) return;
    caller = trigger;
    src = preview;
    nested = !!gallery?.open;
    if (!nested) {
      previous = deepLink ? '' : location.hash;
      address = '#excel-' + link.dataset.model;
      replaceHash(address);
    }
    back.hidden = !nested;
    find('#sheet-context').hidden = nested;
    find('#sheet-context').textContent = 'Excel preview';
    exit.setAttribute('aria-label', nested ? 'Close preview and results' : 'Close preview');
    title.textContent = model.title;
    image.alt = model.title + ' · ' + model.tab + ' worksheet, original settings';
    caption.textContent = model.caption;
    const download = document.createElement('a');
    download.textContent = 'Download Excel';
    download.href = link.href;
    download.download = link.download;
    download.setAttribute('aria-label','Download Excel workbook · '+model.title);
    file.replaceChildren(download);
    renderSteps(model);
    find('#sheet-failed').hidden = true;
    image.hidden = false;
    scale(false);
    showSheet(!window.matchMedia('(max-width: 670px)').matches);
    box.showModal();
    box.scrollTop = math.scrollTop = 0;
    title.focus({preventScroll:true});
  }
  function finish(all = false) {
    if (!box.open) return;
    box.close();
    if (!nested && location.hash === address) replaceHash(previous);
    image.removeAttribute('src');
    file.replaceChildren();
    if (nested && all) gallery.close();
    else caller?.focus({preventScroll:true});
    caller = src = null;
  }
  image.addEventListener('error',()=>{
    if (image.hasAttribute('src')) {
      image.hidden = true;
      find('#sheet-failed').hidden = false;
      zoom.hidden = true;
    }
  });
  back.onclick = () => finish();
  exit.onclick = () => finish(true);
  box.addEventListener('cancel',e=>{e.preventDefault();finish()});
  box.addEventListener('click',e=>{
    const r=box.getBoundingClientRect();
    if(e.target===box&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))finish();
  });
  zoom.onclick = image.onclick = toggleZoom;
  sheetButton.onclick = () => showSheet(true);
  mathButton.onclick = () => showSheet(false);
  for (const preview of document.querySelectorAll('button[data-sheet]')) {
    const model = models[preview.dataset.model];
    preview.setAttribute('aria-haspopup','dialog');
    preview.setAttribute('aria-label','Preview Excel worksheet · '+model.title);
    preview.onclick = () => open(model,preview,preview.nextElementSibling,preview.dataset.sheet,false);
  }
  // Keep the original file link available with or without JavaScript.
  const launch = new Map();
  for (const link of links) {
    const key = link.dataset.model;
    const model = models[key];
    const hash = '#excel-' + key;
    const group = document.createElement('span'), entry = document.createElement('a');
    group.className = 'excel-options';
    entry.href = hash;
    entry.textContent = link.dataset.label || 'Preview Excel';
    entry.setAttribute('aria-label','Preview Excel worksheet · '+model.title);
    entry.setAttribute('aria-haspopup','dialog');
    link.before(group);
    group.append(entry,link);
    if (link.classList.contains('btn')) {
      entry.classList.add('btn');
      link.classList.remove('btn');
    }
    if(!link.hasAttribute('download'))link.download = '';
    link.setAttribute('aria-label','Download Excel workbook · '+model.title);
    link.title = 'Download Excel workbook';
    link.innerHTML = '<svg aria-hidden="true" viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2v10m-4-4 4 4 4-4M3 13v4h14v-4"/></svg>';
    const show = direct => open(model,entry,link,link.dataset.print,direct);
    entry.addEventListener('click', event=>{
      if (event.ctrlKey||event.shiftKey||event.metaKey||event.altKey||event.button!==0) return;
      event.preventDefault();
      show(false);
    });
    launch.set(hash,show);
  }
  function visit() {
    finish();
    launch.get(location.hash)?.(true);
  }
  window.addEventListener('hashchange',visit);
  visit();
})();
