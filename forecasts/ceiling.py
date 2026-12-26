"""Rebuild the exploratory range comparison from the releases. Python 3.10+.

Run python ceiling.py to check the distributed table. Add --write to rebuild
above-range.csv. The dated forecasts, protocol and primary test are separate.
"""
import csv, io, sys
from collections import defaultdict
from pathlib import Path
from decimal import Decimal as D
from statistics import mean, median

ROOT = Path(__file__).resolve().parent

def check(ok, what):
    if not ok:
        raise ValueError(what)

def compute():
    firms = defaultdict(list)
    with (ROOT/'releases.csv').open(encoding='utf-8', newline='') as source:
        for r in csv.DictReader(source):
            if r['symbol'] != 'NVDA':
                firms[r['symbol']].append(r)
    check(len(firms)==9, 'Peer group changed')
    rows=[]
    for name, series in sorted(firms.items()):
        series.sort(key=lambda r:r['released'])
        check(len(series)==20 and len({r['released'] for r in series})==20, name+' history')
        history=[]
        for guide, result in zip(series,series[1:]):
            mid=(D(guide['low'])+D(guide['high']))/2
            high=D(guide['high'])
            actual=D(result['actual'])
            if len(history)>=4:
                adj=mid*median(history[-4:])
                if adj>high:
                    a=100*abs(actual-adj)/actual
                    h=100*abs(actual-high)/actual
                    rows.append(dict(symbol=name,fiscal=result['fiscal'],issued=guide['released'],
                                     high_usd_m=high,adj_usd_m=adj,reported_usd_m=actual,
                                     high_error_pct=h,adj_error_pct=a,reported_above_high=int(actual>high),
                                     adj_closer=int(a<h),guide_url=guide['url'],result_url=result['url']))
            history.append(actual/mid)  # Known with the next guide, never with this one.
    return rows

def summarize(label,rows):
    wins=sum(r['adj_closer'] for r in rows)
    above=sum(r['reported_above_high'] for r in rows)
    h,a=(mean(r[key] for r in rows) for key in ('high_error_pct','adj_error_pct'))
    print(f'{label:15} n={len(rows):2} above={above:2} wins={wins:2} high={h:.4f}% adjusted={a:.4f}%')
    return len(rows),above,wins,h>a

def main():
    rows=compute()
    check(summarize('All',rows)==(75,57,49,True),'Overall')
    better=set()
    for firm in sorted({r['symbol'] for r in rows}):
        if summarize(firm,[r for r in rows if r['symbol']==firm])[-1]:
            better.add(firm)
    check(better=={'FIVE','NET'}, 'Firms where the estimate improved on the high end')
    # This subset was selected after seeing the data. It is a sensitivity check only.
    check(summarize('Other firms',[r for r in rows if r['symbol'] not in better])==(52,36,28,False),'Other firms')
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    csv_path=ROOT/'above-range.csv'
    if sys.argv[1:]==['--write']:
        csv_path.write_text(out.getvalue(),encoding='utf-8',newline='\n')
    check(csv_path.read_text(encoding='utf-8')==out.getvalue(),'Table differs from releases')

if __name__=='__main__':
    main()
