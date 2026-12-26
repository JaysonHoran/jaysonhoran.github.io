"""Calendar split of the frozen issuer panel. Standard Python, offline, no edits by default."""
import csv,sys,statistics,hashlib,io
from collections import defaultdict,Counter
from decimal import Decimal as D
from pathlib import Path

root=Path(__file__).resolve().parent
def read(name):
    return list(csv.DictReader((root/name).open(encoding='utf8')))
def midpoint(x):
    return (D(x['low'])+D(x['high']))/2
def clean(x):
    return str(round(x,6))
def run():
    if not __debug__:raise RuntimeError('Run without -O')
    assert hashlib.sha256((root/'q4-forecasts.csv').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='9d3f3a482327a72adbf1aee796b793abae083a5d4e7eab12a6cc0a8229891276'
    actual=defaultdict(list)
    for row in read('releases.csv'):actual[row['symbol']].append(row)
    pending={x['symbol']:x for x in read('q4-forecasts.csv')}
    pairs={(r['symbol'],r['issued']):r for r in read('pairs.csv')}
    assert len(pairs)==190 and len(pending)==len(actual)==10
    scores=[]
    for name,issuer in sorted(actual.items()):
        entries=sorted(issuer,key=lambda x:x['released'])
        assert len(entries)==20
        for i in range(4,20):
            guide=entries[i]
            trailing=[D(entries[k+1]['actual'])/midpoint(entries[k]) for k in range(i-4,i)]
            assert all(x['released']<guide['released'] for x in entries[:i])
            m=midpoint(guide)
            pred=dict(mid=m,high=D(guide['high']),rolling=m*statistics.median(trailing),latest=m*trailing[-1],bump=m*D('1.02'),flat=D(guide['actual']))
            reference=pending[name] if i==19 else pairs[name,guide['released']]
            assert all(abs(D(reference[k])-v)<D('0.000001') for k,v in pred.items())
            assert reference['guidance_source']==guide['url']
            if i==19:continue
            result=entries[i+1]
            assert reference['released']==result['released']>guide['released']
            assert reference['result_source']==result['url'] and D(reference['actual'])==D(result['actual'])
            if name!='NVDA':scores.append((name,guide['released'],result['released'],D(result['actual']),pred))
    assert len(scores)==135
    out=[]
    for period in ['2024-10-01','2025-01-01','2025-04-01','2025-07-01','2025-10-01']:
        before=[x for x in scores if x[2]<period]
        after=[x for x in scores if x[1]>=period]
        overlap=[x for x in scores if x[1]<period<=x[2]]
        assert len(before)+len(after)+len(overlap)==135 and len(overlap)==9
        for group,sample in [('before',before),('after',after)]:
            assert len({x[0] for x in sample})==9 and len(set(Counter(x[0] for x in sample).values()))==1
            for k in pred:
                errors=[abs(x[4][k]-x[3]) for x in sample]
                mape=100*sum(a/b[3] for a,b in zip(errors,sample))/len(sample)
                wape=100*sum(errors)/sum(x[3] for x in sample)
                out.append(dict(cutoff=period,window=group,n=len(sample),excluded=len(overlap),method=k,mape_pct=clean(mape),wape_pct=clean(wape)))
    for d in sorted(set(r['cutoff'] for r in out)):
        print(d,*[min([r for r in out if r['cutoff']==d and r['window']==g],key=lambda r:D(r['mape_pct']))['method'] for g in ('before','after')])
    stream=io.StringIO()
    w=csv.DictWriter(stream,fieldnames=out[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(out)
    result=root/'calendar.csv'
    if sys.argv[1:]==['--write']:result.write_text(stream.getvalue(),encoding='utf8',newline='\n')
    assert result.read_text(encoding='utf8')==stream.getvalue()
    print('All forecast values and all 60 date-split rows recomputed. The ten pending forecasts remain unscored.')
if __name__=='__main__':run()
