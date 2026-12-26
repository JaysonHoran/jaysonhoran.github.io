"""Run with Python 3.10 or later. No connection needed."""
import json,datetime as dt
from pathlib import Path
if not __debug__:raise RuntimeError("Run Python with assertions enabled")
base=Path(__file__).parent
D=json.loads((base/'bridges.json').read_text('utf8'))
rows=json.loads((base/'filings.json').read_text('utf8'))
assert len(rows)==len(set(r['accession'] for r in rows))==688 and len(set(r['symbol'] for r in rows))==116
index={(r['symbol'],r['end']):r for r in rows}
assert len(index)==len(rows)
for r in rows:
 assert str(dt.date.fromisoformat(r['start'])-dt.timedelta(days=1))==r['prior_end']
 assert r['filing']==f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{r['accession'].replace('-','')}/{r['accession']}-index.html"
diff=[];pairs=0
for y in rows:
 x=index.get((y['symbol'],y['prior_end']))
 if x and x['out'] and y['prev_out']:
  pairs+=1
  if x['out']!=y['prev_out']:diff.append([x['symbol'],x['end'],x['out'],y['prev_out'],x['filing'],y['filing']])
assert pairs==D['count']==353 and len(diff)==24 and sorted(diff)==sorted(D['diffs'])
print('116 issuers, 688 filings, 353 repeated dates, 24 differences')
for sym,key,totals in [('CRM','salesforce',(84,0,0,144,-60,32045)),('AVGO','broadcom',(270,544,61,108,645,18076))]:
 arr=D[key]
 assert all(x[6]==y[1] for x,y in zip(arr,arr[1:]))
 for year,start,issued,deal,tax,bought,end,cash in arr:
  r,=[r for r in rows if r['symbol']==sym and int(r['end'][:4])==year]
  assert r['paid']==cash*10**6 and r['prev_out']==start*10**6
  assert start+issued+deal-tax-bought==end
  if sym=='CRM':
   assert r['issued']-r['prev_issued']==issued*10**6
   assert r['issued']-sum(x[5] for x in arr if x[0]<=year)*10**6==end*10**6
  if sym=='CRM' and year==2023:
   assert r['out']==1009000000 and index['CRM','2024-01-31']['prev_out']==end*10**6
  else:assert r['out']==end*10**6
 assert tuple(sum(x[i] for x in arr) for i in (2,3,4,5))+(arr[-1][6]-arr[0][1],sum(x[7] for x in arr))==totals
 print(sym,totals)
for (y,i,t),n in zip(D['boeing'],[582320138,588917452,597589776,609515023,749216319,784698272],strict=True):
 r=index['BA',str(y)+'-12-31']
 assert r['issued']==r['out']==i==1012261159 and (r['ts'] or r['tcs'])==t and i-t==n
r=index['LRCX','2026-06-28']
assert r['out']==r['issued']==1251278000 and r['tcs']==1710109000
assert D==json.loads((base/'index.html').read_text('utf8').split('id="facts">')[1].split('</script>')[0])
print('Boeing, Lam Research and embedded data agree. This verifies arithmetic and consistency only.')
