"""Rebuild the dated study from releases.csv, without internet or third-party libraries."""
import csv, json, sqlite3, statistics as stats, datetime as dt, collections, math, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
def write(name,rows):
    with open(name,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def run():
    if not __debug__:raise RuntimeError('Run without -O so validation is enabled.')
    records=collections.defaultdict(list)
    with open('releases.csv',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            for k in ['low','high','actual','prior']:
                r[k]=float(r[k]) if r[k] else None
            records[r['symbol']].append(r)
    assert len(records)==10 and len({r['url'] for items in records.values() for r in items})==200
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    db.execute("""CREATE TABLE releases(symbol TEXT,slot TEXT,fiscal TEXT,ended TEXT,released TEXT,actual REAL,prior REAL,low REAL,high REAL,url TEXT,pos INTEGER,PRIMARY KEY(symbol,pos),UNIQUE(symbol,slot))""")
    audit=0
    for sym,rows in records.items():
        assert len(rows)==20
        for i,r in enumerate(rows):
            y,q=divmod(2021*4+3+i,4)
            assert r['slot']==f'{y}Q{q+1}' and r['fiscal']==f'{y+int(sym in ("NVDA","MRVL"))}Q{q+1}'
            assert r['url'].startswith('https://') and r['actual']>0 and r['high']>=r['low']>0
            assert (r['low']==r['high'])==(sym=='INTC' and i<2)
            date=dt.date.fromisoformat
            assert 7<(date(r['released'])-date(r['ended'])).days<69
            if i:
                assert rows[i-1]['released']<r['ended']
                assert 80<=(date(r['ended'])-date(rows[i-1]['ended'])).days<=101
                assert .7<r['actual']/((rows[i-1]['high']+rows[i-1]['low'])/2)<1.35
            if i>=4 and r['prior'] is not None:
                gap=abs(rows[i-4]['actual']-r['prior'])
                assert gap<=.05 if sym=='MRVL' and i==4 else gap<1e-6
                audit+=1
            r['pos']=i
            db.execute("INSERT INTO releases VALUES(:symbol,:slot,:fiscal,:ended,:released,:actual,:prior,:low,:high,:url,:pos)",r)
    assert audit==144
    db.executescript(Path('study.sql').read_text(encoding='utf8'))
    def query(sql):return [dict(r) for r in db.execute(sql)]
    db.execute("CREATE TABLE earlier_releases AS SELECT * FROM releases WHERE 0")
    with open('earlier.csv',encoding='utf8') as f:
        earlier=list(csv.DictReader(f))
    assert len(earlier)==16
    for i,r in enumerate(earlier):
        assert r['symbol']=='NVDA'
        y,q=divmod(2017*4+3+i,4)
        assert r['slot']==f'{y}Q{q+1}' and r['fiscal']==f'{y+1}Q{q+1}'
        r['pos']=i-16
        for k in ('actual','prior','low','high'):r[k]=float(r[k])
        assert r['high']>r['low']>0 and r['actual']>0 and r['url'].startswith('https://nvidianews.nvidia.com/')
        db.execute("INSERT INTO earlier_releases VALUES(:symbol,:slot,:fiscal,:ended,:released,:actual,:prior,:low,:high,:url,:pos)",r)
    db.executescript(Path('history.sql').read_text(encoding='utf8'))
    series=query('SELECT * FROM revenue_history ORDER BY symbol,ended')
    assert len(series)==len(set(r['url'] for r in series))==216
    for ticker,entries in records.items():
        rows=earlier+entries if ticker=='NVDA' else entries
        history=[r for r in series if r['symbol']==ticker]
        assert len(history)==len(rows)
        for i,r in enumerate(rows):
            item=history[i]
            assert r['ended']==item['ended'] and r['ended']<r['released']
            assert i==0 or rows[i-1]['released']<r['ended']
            if i>=4 and ticker=='NVDA':assert r['prior']==rows[i-4]['actual']
            values=[x['actual'] for x in rows[:i+1]]
            def change(a,b):return 100*(a-b)/b
            last_mid=(rows[i-1]['low']+rows[i-1]['high'])/2 if i else None
            compare={'qoq_pct':change(values[-1],values[-2]) if i else None,
                     'yoy_pct':change(values[-1],values[-5]) if i>=4 else None,
                     'four_q_m':sum(values[-4:]) if i>=3 else None,
                     'four_q_growth_pct':change(sum(values[-4:]),sum(values[-8:-4])) if i>=7 else None,
                     'original_mid_m':last_mid,
                     'surprise_pct':change(r['actual'],last_mid) if i else None}
            for k,v in compare.items():
                assert item[k] is None if v is None else abs(item[k]-v)<1e-7
    write('revenue-history.csv',series)
    Path('history.js').write_text('const revenues='+json.dumps(series,allow_nan=False,separators=(',',':'))+';\n',encoding='utf8')
    print('History verified:',len(series),'releases,',sum(r['original_mid_m'] is not None for r in series),'pairs.')
    data=query('SELECT * FROM projections ORDER BY symbol,pos')
    assert len(data)==200
    pairs=[r for r in data if r['actual'] is not None]
    test=[r for r in pairs if r['rolling'] is not None]
    peers=[r for r in test if r['symbol']!='NVDA']
    pending=query('SELECT * FROM next_test ORDER BY symbol')
    assert (len(pairs),len(test),len(peers),len(pending))==(190,150,135,10)
    methods=['mid','high','rolling','flat','latest','bump']
    # Independent walk through each origin, including unscored forecasts.
    for r in data:
        rows=records[r['symbol']]
        i=r['pos']
        if i<4:
            assert r['rolling'] is None
            continue
        ratios=[]
        for j in range(i-4,i):
            x,z=rows[j],rows[j+1]
            assert z['released']<=r['issued']
            ratios.append(2*z['actual']/(x['low']+x['high']))
        a=rows[i]
        mid=(a['low']+a['high'])/2
        for name,value in zip(methods,[mid,a['high'],mid*stats.median(ratios),a['actual'],mid*ratios[-1],mid*1.02]):
            assert abs(value-r[name])<1e-7
    def metrics(items,method):
        ae=[abs(r[method]-r['actual']) for r in items]
        ape=[100*e/r['actual'] for r,e in zip(items,ae)]
        return dict(n=len(items),mape=stats.mean(ape),median_ape=stats.median(ape),wape=100*sum(ae)/sum(x['actual'] for x in items),
                    mae=stats.mean(ae),mpe=stats.mean(100*(r[method]/r['actual']-1) for r in items),
                    wins=sum(abs(r[method]-r['actual'])<abs(r['mid']-r['actual']) for r in items))
    scores=query('SELECT * FROM scorecard ORDER BY symbol,method')
    for sc in scores:
        check=metrics([x for x in test if x['symbol']==sc['symbol']],sc['method'])
        for k in check.keys()&sc.keys():assert abs(sc[k]-check[k])<1e-7
        sc['median_ape']=check['median_ape']
    windows={'Peer group':peers,'All issuers':test,'Without chips':[r for r in peers if r['symbol'] not in ('TSM','AMD','INTC','MRVL')],
             'First 8':[r for r in peers if r['slot']<'2025Q1'],'Last 7':[r for r in peers if r['slot']>='2025Q1']}
    for col in ('symbol','slot'):
        for key in sorted(set(r[col] for r in peers)):windows['Omit '+key]=[r for r in peers if r[col]!=key]
    checks=[dict(window=k,method=m,**metrics(L,m)) for k,L in windows.items() for m in methods]
    for a in query('SELECT * FROM peer_tests'):
        b=next(x for x in checks if x['method']==a['method'])
        for k in (a.keys()&b.keys())-{'method'}:assert abs(a[k]-b[k])<1e-7
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    with sqlite3.connect('study.tmp') as dest:db.backup(dest)
    dest.close()
    os.replace('study.tmp','guidance.sqlite')
    write('pairs.csv',pairs)
    write('scorecard.csv',scores)
    write('pending.csv',pending)
    write('sensitivity.csv',checks)
    Path('panel.js').write_text('const panel='+json.dumps(data,allow_nan=False,separators=(',',':'))+';\n',encoding='utf8')
    for a in checks[:6]:print(a['method'],'MAPE',round(a['mape'],4),'median',round(a['median_ape'],4),'WAPE', round(a['wape'],4),a['wins'])
    print('PASS:',len(records),'issuers,',audit,'year-over-year cross-checks,',len(test),'scored pairs,',len(pending),'unscored.')
if __name__=='__main__':run()
