"""Rebuild every case, separately join the two tags in SQLite, and replay each filing date."""
import sqlite3,io
from engine import *
def read():
    return json.loads(gzip.decompress((root/'facts.json.gz').read_bytes()))
def check(data):
    con=sqlite3.connect(':memory:')
    con.executescript('create table f(sym, tag, a, b, form, fp, dt, id, v);')
    con.executemany('insert into f values(?,?,?,?,?,?,?,?,?)',
        ((d['ticker'],i,x['start'],x['end'],x['form'],x['fp'],x['filed'],x['accn'],x['val'])
        for d in data for i,tag in enumerate(TAGS) for x in d['facts'][tag]))
    sql="""
    WITH pairs AS (
      SELECT sym,form,a,b,dt,id,max(case when tag=0 then v end) as op,max(case when tag=1 then v end) as cap
      FROM f WHERE substr(id,12,2)=substr(dt,3,2)
      AND ((form='10-K' AND fp='FY' AND julianday(b)-julianday(a) BETWEEN 350 AND 375 AND julianday(dt)-julianday(b) BETWEEN 1 AND 123)
      OR (form='10-Q' AND fp='Q3' AND julianday(b)-julianday(a) BETWEEN 259 AND 284 AND julianday(dt)-julianday(b) BETWEEN 1 AND 90))
      GROUP BY sym,form,a,b,dt,id
      HAVING count(distinct case when tag=1 then v end)=1 AND count(distinct case when tag=0 then v end)=1 AND cap>=0
    ), ranked AS (
      SELECT *,row_number() OVER(PARTITION BY sym, form,a ORDER BY dt,id,b) as seq FROM pairs
    ), q AS (SELECT *,op-cap as net FROM ranked WHERE form='10-Q' AND seq=1),
       k AS (SELECT *,op-cap as net FROM ranked WHERE form='10-K' AND seq=1)
    SELECT q.sym, p.id,h.id,q.id,b.id, q.net+h.net-p.net,q.net*4,h.net,h.net-q.net,b.net-q.net,q.net-p.net,b.net-h.net,
           b.net-q.net-h.net+p.net
    FROM q JOIN k h ON h.sym=q.sym AND h.b=date(q.a,'-1 day') AND h.dt<q.dt
      JOIN q p ON p.sym=h.sym AND p.a=h.a AND p.dt<h.dt AND julianday(h.b)-julianday(p.b) BETWEEN 77 AND 105
      LEFT JOIN k b ON b.sym=q.sym AND b.a=q.a AND b.dt>q.dt AND b.cap>=q.cap AND julianday(b.b)-julianday(q.b) BETWEEN 77 AND 105
    WHERE q.dt>='2015-01-01' and h.cap>=p.cap
    """
    rows=compute(data)
    ix='ticker prev9_id prev12_id now9_id now12_id carry linear3 flat q4_required q4 ytd_delta annual_delta error'.split()
    assert sorted(con.execute(sql))==sorted(tuple(r[i] for i in ix) for r in rows)
    assert len({r['now9_id'] for r in rows})==len(rows)
    assert len({int(d['cik']) for d in data})==len(data)
    assert len(rows)==801
    raw=[r for d in data for r in ledgers(d,screen=False)]
    bad=[r for r in raw if r['prev12_cap']<r['prev9_cap']]
    assert len(raw)==813 and len(bad)==12 and {r['ticker'] for r in bad}=={'INTU'}
    print('Prior annual PP&E below prior nine months for',len(bad),'Intuit windows. Excluded before scoring.')
    print('Unscreened sensitivity')
    summarize(raw)
    with (root/'cases.csv').open(encoding='utf8',newline='') as f:
        assert list(csv.DictReader(f))==[{k:str(v) if v is not None else '' for k,v in r.items()} for r in rows]
    print('Independent SQL join agrees on all cases, filing IDs and derived dollar amounts.')
    by={d['ticker']:d for d in data}
    for r in rows:
        then=next(t for t in ledgers(by[r['ticker']],r['now9_filed']) if t['now9_id']==r['now9_id'])
        assert then['now12_id'] is None
        for k,v in then.items():
            if not k.startswith('now12_') and k not in ['status','q4','annual_delta','error','flip']:assert v==r[k]
        if r['flip'] is not None:
            assert r['annual_delta']==r['ytd_delta']+r['error']
            assert r['flip']==((r['q4']-r['q4_required'])*r['ytd_delta']<0)
    print('All',len(rows),'Q3 cutoffs reproduced every input and excluded the target filing.')
    return rows
def conflict(r):
    return (r['linear3']-3*r['flat'])*r['ytd_delta']<0
def win(r):
    return abs(r['error'])*3<abs(r['linear3']-3*r['now12_net'])
def run(rows):
    s=[r for r in rows if r['flip'] is not None]
    assert all(r['linear3']!=3*r['flat'] and r['ytd_delta'] and r['annual_delta'] and r['prev12_op'] for r in s)
    summarize(rows)
    def print_group(group):
        for value in [True,False]:
            t=[r for r in group if conflict(r)==value]
            print(('opposite' if value else 'same'),len(t),'cases',sum(r['flip'] for r in t),'reversals',sum(win(r) for r in t),'carry wins')
    print_group(s)
    for label in [True,False]:
        print('2015–2020' if label else '2021–2026')
        print_group([r for r in s if (r['now9_filed']<'2021')==label])
    print('Condition on absolute YTD gap divided by absolute prior annual operating cash')
    for a,b in [(0,5),(5,10),(10,25),(25,float('inf'))]:
        print(a,'to',b,'percent, upper bound excluded')
        print_group([r for r in s if a<=100*abs(r['ytd_delta']/r['prev12_op'])<b])
    def ratio(t):
        def rate(x):return statistics.mean(r['flip'] for r in t if conflict(r)==x)
        return rate(True)/rate(False)
    leave=[ratio([r for r in s if r['ticker']!=sym]) for sym in {r['ticker'] for r in s}]
    print('Reversal frequency ratio',round(ratio(s),4),'leaving one issuer out range',round(min(leave),4),round(max(leave),4))
    for name,x in [('carry',lambda r:r['carry']),('linear',lambda r:r['linear3']/3),('flat',lambda r:r['flat'])]:
        print(name,'median absolute error as % of |prior FY CFO|',round(statistics.median(100*abs((x(r)-r['now12_net'])/r['prev12_op']) for r in s),3))
if __name__=='__main__':run(check(read()))
