"""Sensitivity of the shortfall count to a third purchase concept. Python 3.10+.
Run python coverage.py. Optionally supply the original companyfacts.zip as argument.
Offline mode checks the ten extra amounts supplied in other-purchases.csv.
"""
import csv, hashlib, json, sys, zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
tag='PaymentsToAcquireOtherProductiveAssets'
def table(name):
    with (base/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def check(ok):
    if not ok:raise ValueError('Source or result mismatch')
rows=table('annual.csv')
extra=table('other-purchases.csv')
lookup={r['accession']:r for r in extra}
check(len(rows)==688 and len(lookup)==len(extra)==10)
if len(sys.argv)>1:
    found={}
    with zipfile.ZipFile(sys.argv[1]) as z:
        for ticker in sorted({r['symbol'] for r in rows if not r['capex']}):
            b=z.read(ticker.lower()+'.json')
            facts=json.loads(b)['facts']['us-gaap'].get(tag,{}).get('units',{}).get('USD',[])
            for r in rows:
                if r['symbol']!=ticker or r['capex']:continue
                check(hashlib.sha256(b).hexdigest()==r['source_hash'])
                values={v['val'] for v in facts if (v['accn'],v.get('start'),v['end'],v['filed'],v['form'],v.get('fp'))==(r['accession'],r['start'],r['end'],r['filed'],'10-K','FY')}
                check(len(values)<=1)
                if values:found[r['accession']]=str(values.pop())
    check(found=={a:r[tag] for a,r in lookup.items()})
for use in [False,True]:
    n=gaps=before=0
    for r in rows:
        amount=r['capex']
        if use and r['accession'] in lookup:
            item=lookup[r['accession']]
            check(not amount and all(item[k]==r[k] for k in ('start','end','filed','symbol','filing')))
            amount=item[tag]
        if not amount or not int(r['paid'] or 0):continue
        left=int(r['cash'])-int(amount)
        n+=1
        gaps+=left<int(r['paid'])
        before+=left<0
    check((n,gaps,before)==(539 if use else 537,115,20))
    print('With additional concept' if use else 'Original',f'{gaps}/{n} ({gaps/n:.2%}), {before} already negative.')
