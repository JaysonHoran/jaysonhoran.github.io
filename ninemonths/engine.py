"""Build the Q3 cash experiment from original facts. Python 3.10+, standard library."""
from pathlib import Path
from collections import defaultdict,Counter
from datetime import date,timedelta
import json,hashlib,zipfile,gzip,csv,sys,statistics
TAGS=['NetCashProvidedByUsedInOperatingActivities','PaymentsToAcquirePropertyPlantAndEquipment']
stop='2026-12-19'
DAY=date.fromisoformat
root=Path(__file__).resolve().parent
def collect(sym,buf):
 d=json.loads(buf)
 sel={'ticker':sym,'cik':d['cik'],'name':d['entityName'],'sha256':hashlib.sha256(buf).hexdigest(),'facts':{}}
 for tag in TAGS:
  sel['facts'][tag]=[{k:r[k] for k in ('start','end','form','fp','filed','val','accn')} for r in d['facts'].get('us-gaap',{}).get(tag,{}).get('units',{}).get('USD',[]) if r.get('start') and r['filed']<=stop and r.get('fp') in ('FY','Q3') and r.get('form') in ('10-K','10-Q') and r.get('end')>='2013-01-01']
 return sel
def reports(d,cutoff=stop):
 groups=defaultdict(lambda:[set(),set()])
 for i,tag in enumerate(TAGS):
  for f in d['facts'][tag]:
   if f['filed']>cutoff or f['accn'].split('-')[1]!=f['filed'][2:4]:continue
   annual=(f['form'],f['fp'])==('10-K','FY')
   if not annual and (f['form'],f['fp'])!=('10-Q','Q3'):continue
   a,b,c=map(DAY,(f['start'],f['end'],f['filed']))
   days=(b-a).days+1
   if not 0<(c-b).days<=(123 if annual else 90):continue
   if not (351<=days<=376 if annual else 260<=days<=285):continue
   groups[(annual,f['start'],f['end'],f['filed'],f['accn'])][i].add(f['val'])
 data={}
 for (annual,a,b,dt,acc),v in sorted(groups.items(),key=lambda kv: (kv[0][3],kv[0][4],kv[0][2])):
  if any(len(t)!=1 for t in v):continue
  op,cap=(next(iter(t)) for t in v)
  if cap<0 or any(type(t)!=int or abs(t)>2**50 for t in (op,cap)):continue
  k=annual,a
  if k in data:continue
  data[k]={'a':a,'b':b,'filed':dt,'id':acc,'op':op,'cap':cap,'net':op-cap}
 return data
def pair(q,k):
 return q and k and q['a']==k['a'] and q['filed']<k['filed'] and 77<=(DAY(k['b'])-DAY(q['b'])).days<=105
def ledgers(d,cutoff=stop,screen=True):
 table=reports(d,cutoff)
 ends={r['b']:r for (isfy,_),r in table.items() if isfy}
 rows=[]
 for (annual,a),cur in sorted(table.items()):
  if annual or cur['filed']<'2015-01-01':continue
  old=ends.get((DAY(a)-timedelta(days=1)).isoformat())
  if not old or old['filed']>=cur['filed']:continue
  pre=table.get((False,old['a']))
  if not pair(pre,old):continue
  if screen and old["cap"]<pre["cap"]:continue
  fy=table.get((True,a))
  if not pair(cur,fy) or (screen and fy["cap"]<cur["cap"]):fy=None
  r={'ticker':d['ticker'],'name':d['name'],'cik':d['cik']}
  for label,record in [('prev9',pre),('prev12',old),('now9',cur),('now12',fy)]:
   for k in cur:r[label+'_'+k]=record[k] if record else None
  r.update(carry=cur['net']+old['net']-pre['net'],linear3=cur['net']*4,flat=old['net'],q4_required=old['net']-cur['net'])
  if fy:
   gap=fy['net']-old['net']; ytd=cur['net']-pre['net']
   r.update(status='scored',q4=fy['net']-cur['net'],ytd_delta=ytd,annual_delta=gap,flip=bool(gap*ytd<0),error=fy['net']-r['carry'])
  else:
   r.update(status='unscored',q4=None,ytd_delta=cur['net']-pre['net'],annual_delta=None,flip=None,error=None)
  rows.append(r)
 return rows
def compute(data):
 return [r for d in data for r in ledgers(d)]
def summarize(rows):
 s=[r for r in rows if r['status']=='scored']
 print('Scored, issuers, reversals, unscored:',len(s),len({r['ticker'] for r in s}),sum(r['flip'] for r in s),len(rows)-len(s))
 for name,func in [('annualized',lambda r:r['linear3']),('flat',lambda r:3*r['flat'])]:
  diff=[abs(func(r)-3*r['now12_net'])-3*abs(r['error']) for r in s]
  print('carry vs',name,'wins, ties, losses:',sum(x>0 for x in diff),diff.count(0),sum(x<0 for x in diff))
 print('Filing-year coverage:',sorted(Counter(r['now9_filed'][:4] for r in s).items()))
def write(rows,out):
 with out.open('w',encoding='utf8',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
if __name__=='__main__':
 if len(sys.argv)>1:
  with zipfile.ZipFile(sys.argv[1]) as z:
   data=[collect(Path(n).stem.upper(),z.read(n)) for n in sorted(z.namelist()) if n.endswith('.json')]
  (root/'facts.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
  write(compute(data),root/'cases.csv')
 else:
  data=json.loads(gzip.decompress((root/'facts.json.gz').read_bytes()))
 rows=compute(data);summarize(rows)



