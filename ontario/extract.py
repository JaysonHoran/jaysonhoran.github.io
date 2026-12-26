"""Rebuild the 3,009-return extract from the 28 original Ontario ZIPs. See Method.md before updating."""
import csv, hashlib, io, itertools, sys, zipfile
from pathlib import Path
from decimal import Decimal as D
from collections import defaultdict,Counter
from urllib.request import urlopen
root=Path(__file__).parent
raw=Path(sys.argv[1]) if len(sys.argv)>1 else root/'raw'
raw.mkdir(exist_ok=True)
series={10:{9910:'revenue',2020:'expense',2030:'plus2030',2040:'plus2040',2045:'psab',2099:'surplus'},53:{1010:'start_surplus',1099:'capital',1299:'other',1301:'remeasurement',1410:'change',1420:'opening',1422:'adjustment',1423:'restated',1421:'oci',9910:'closing'},70:{9930:'assets',9940:'liabilities',9945:'net_assets'},40:{}}
cols={7:'gross',12:'transfers',13:'support',11:'net_cost'}
if not __debug__: raise RuntimeError('Run without -O for validation')
components={1020:'purchases',1030:'amortization',1031:'contributed',1032:'construction',1040:'loss',1050:'proceeds',1060:'writedown',1070:'other1070',1071:'other1071'}
def cents(n):
 return D(str(n or 0)).quantize(D('0.01'))
capital=defaultdict(dict)
observations={}
entries={}
counts={}
raw_sources=[]
def rows(path,s):
 import openpyxl
 with zipfile.ZipFile(path) as z:
  f=z.read(path.stem+'.xlsx')
 doc=openpyxl.load_workbook(io.BytesIO(f),read_only=True,data_only=True)
 it=doc.worksheets[0].iter_rows(min_row=5,values_only=True)
 keys=next(it)
 for r in it:
  if str(r[1])==str(year):yield dict(zip(keys,r))
 doc.close()
assert hashlib.sha256((root/'sources.csv').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='0de5868c2a147927c35c4dc7e4975c4e1e4010a209ee96542c4220b6dec66d8a', 'Source manifest changed'
with (root/'sources.csv').open(encoding='utf8') as f:sources=list(csv.DictReader(f))
assert len(sources)==28
for source in sources:
 path=raw/source['name']
 if not path.exists():
  with urlopen(source['url'],timeout=90) as body:path.write_bytes(body.read())
 if hashlib.sha256(path.read_bytes()).hexdigest()!=source['sha256']:raise ValueError(f'{path} has changed. Recheck the revision before continuing.')
 year,s=map(int,path.stem[7:].split('-'))
 linekeys=set()
 for r in rows(path,s):
  if not r['Line']:continue
  k=int(r['Line'])
  mid=int(r['MunID'])
  if s==53 and k in components:
   assert components[k] not in capital[year,mid]
   capital[year,mid][components[k]]=cents(r['53 xxxx 01'])
  if (k not in series[s] and s!=40) or (s==40 and k!=9910):continue
  key=year,int(r['MunID'])
  assert (key,k) not in linekeys
  linekeys.add((key,k))
  name=str(r['Municipality']).strip()
  v=entries.setdefault(key,dict(year=year,id=key[1],name=name,tier=r['Tier']))
  assert v['name']==name and v['tier']==r['Tier']
  for col,title in (cols if s==40 else {1:series[s][k]}).items():
   value=r[f'{s} xxxx {col:02}']
   if value is not None and str(value)!='':v[title]=D(str(value)).quantize(D('0.01'))
 counts[year,s]=len({key for key,k in linekeys})
 assert counts[year,s]==int(source['count'])
 ids={key for key,k in linekeys}
 assert observations.setdefault(year,ids)==ids
output=[]
for (year,mid),v in sorted(entries.items()):
 for title in ['oci','adjustment','plus2030','plus2040','psab']:v.setdefault(title,D(0))
 if year<2023:v.setdefault('remeasurement',D(0))
 if year<2022:v.setdefault('restated',v['opening'])
 for k in ['support','transfers']:v.setdefault(k,D(0))
 v['gap']=v['closing']-v['net_assets']
 v['opposite']=int(v['surplus']>0 and v['change']<0)
 for label in components.values():v[label]=capital[year,mid].get(label,D(0))
 assert abs(sum(v[label] for label in components.values())-v['capital'])<=D('0.02')
 output.append(v)
fields='year id name tier revenue gross transfers support net_cost expense plus2030 plus2040 psab surplus start_surplus capital other remeasurement change opening adjustment restated oci closing assets liabilities net_assets gap opposite'.split()+list(components.values())
def write(name,fields,rows):
 with (root/name).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader()
  for r in rows:
   w.writerow({k:int(r[k]) if isinstance(r[k],D) and int(r[k])==r[k] else r[k] for k in fields})
assert all(set(r)==set(fields) for r in output)
write('returns.csv',fields,output)
print(len(output),counts)

