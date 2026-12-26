"""Recompute seven annual cross-sections, adjacent pairs and browser inputs. No dependencies."""
import csv, json, hashlib, io, sys
from pathlib import Path
from decimal import Decimal as D
from collections import Counter

ROOT = Path(__file__).resolve().parent
YEARS = range(2019, 2026)
TIERS = ['all','LT','ST','UT']
def normalized(name):
    return (ROOT/name).read_bytes().replace(b'\r\n', b'\n')

def records(name):
    return list(csv.DictReader(io.StringIO(normalized(name).decode('utf8'))))

def validate_sources():
    for file, digest in {
        'returns.csv':'66d889a0c7199964d7cea7432d67e5a056d3fe8ae9607561f260656669c5fff9',
        'sources.csv':'0de5868c2a147927c35c4dc7e4975c4e1e4010a209ee96542c4220b6dec66d8a'
    }.items():
        assert hashlib.sha256(normalized(file)).hexdigest()==digest, file

def tabulate(rows):
    by={(r['id'],r['year']):r for r in rows}
    assert len(by)==len(rows)==3009
    ids={r['id'] for r in rows}
    assert len(ids)==444
    assert all(len({by[i,y]['tier'] for y in YEARS if (i,y) in by})==1 for i in ids)
    full={i for i in ids if all((i,y) in by for y in YEARS)}
    fixed={i for i in full if all(by[i,y]['surplus']>0 for y in YEARS)}
    assert len(full)==368 and len(fixed)==250
    for r in rows:
        assert r['revenue']>0
        assert abs(sum(list(r.values())[29:])-r['capital'])<=D('0.02')
    # Independently published Vaughan statements, 2022 and comparative 2021.
    for year,surplus,contribution,outlay,total,change in (
        (2021,228961001,184837997,88586340,273424337,47986376),
        (2022,358676705,285437065,189787037,475224102,-31482248)):
        r=by[19028,year]
        assert r['surplus']==surplus and r['change']==change
        assert -r['purchases']==outlay and -r['contributed']==contribution
        assert contribution+outlay==total
    annual=[]; pairs=[]
    for tier in TIERS:
        for group,candidates in [('available',ids),('complete',full),('always_surplus',fixed)]:
            scope={i for i in candidates if tier=='all' or by[i,2019]['tier']==tier}
            for y in YEARS:
                present=[by[i,y] for i in scope if (i,y) in by]
                surplus=[r for r in present if r['surplus']>0]
                fall=[r for r in surplus if r['change']<0]
                annual.append(dict(tier=tier,cohort=group,year=y,available=len(present),
                    surplus=len(surplus),fall=len(fall),fall_over_1pct=sum(-r['change']*100>r['revenue'] for r in fall)))
                if y==2019:continue
                moves=Counter((by[r['id'],y-1]['change']<0,r['change']<0) for r in surplus
                    if (r['id'],y-1) in by and by[r['id'],y-1]['surplus']>0)
                pairs.append(dict(tier=tier,cohort=group,prior=y-1,year=y,
                    matched=sum(moves.values()),neither=moves[False,False],new_fall=moves[False,True],
                    ceased_fall=moves[True,False],both=moves[True,True]))
    assert [x['fall'] for x in annual[14:21]]==[36,32,44,88,110,93,86]
    assert sum(x['fall_over_1pct'] for x in annual[:7])==729
    assert tuple(list(pairs[2].values())[-5:])==(368,199,96,28,45)
    return annual,pairs

def outputs(rows):
    for name,arr in zip(('annual.csv','transitions.csv'),tabulate(rows)):
        stream=io.StringIO()
        w=csv.DictWriter(stream,arr[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(arr)
        yield name,stream.getvalue().encode('utf8')
    def number(x):
        if not isinstance(x,D):return x
        return int(x) if int(x)==x else float(x)
    a=[[number(x) for x in r.values()] for r in rows]
    yield 'data.js',('const data='+json.dumps(a,separators=(',',':'),ensure_ascii=False)+';\n').encode('utf8')

def run(regenerate=False):
    if not __debug__: raise RuntimeError('Run without -O')
    validate_sources()
    rows=[{k:v if k in ('name','tier') else D(v) for k,v in r.items()} for r in records('returns.csv')]
    for name,body in outputs(rows):
        if regenerate:(ROOT/name).write_bytes(body)
        assert normalized(name)==body,name
    print('Verified 3,009 capital subtotals, 84 annual rows, 72 paired comparisons and all browser data.')
if __name__=='__main__':run(sys.argv[1:]==['--write'])
