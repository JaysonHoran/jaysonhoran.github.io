"""Optional raw workbook check. Pass a folder of Schedule 53 ZIPs or an archive containing them."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from decimal import Decimal
from io import BytesIO
from hashlib import sha256
import sys,csv
base=Path(__file__).resolve().parent
def check(ok,reason):
 if not ok:raise ValueError(reason)
def read(name):
 with ((base.parent/'balances'/name if name in ('returns.csv','sources.csv') else base/name)).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def source(folder,year):
 stem=f'VIEWFIR{year}-53'
 name=stem+'.zip'
 if folder.is_dir():data=(folder/name).read_bytes()
 else:
  with ZipFile(folder) as outer:data=outer.read(name)
 digest=next(x['sha256'] for x in read('sources.csv') if x['name']==name)
 check(sha256(data).hexdigest()==digest,name+' differs from the saved edition. Check for revisions.')
 with ZipFile(BytesIO(data)) as z:
  with ZipFile(BytesIO(z.read(stem+'.xlsx'))) as w:
   ss=[''.join(i.itertext()) for i in ET.fromstring(w.read('xl/sharedStrings.xml'))]
   page=ET.fromstring(w.read('xl/worksheets/sheet1.xml'))
   for record in page.find('{*}sheetData'):
    row=int(record.get('r'))
    if row<6:continue
    cols={}
    for cell in record:
     col=cell.get('r').rstrip('0123456789')
     v=cell.findtext('{*}v')
     if v!=None:cols[col]=ss[int(v)] if cell.get('t')=='s' else v
    if not cols.get('J') or int(cols['J'])<1000:continue
    check(int(cols['B'])==year,'year')
    yield row,int(cols['F']),int(cols['J']),Decimal(cols['K']),cols['D'].strip()
def main(folder):
 data=read('returns.csv')
 index={(int(d['year']),int(d['id'])):d for d in data}
 check(len(index)==len(data)==3009,'duplicate keys')
 rows={(int(v['Year']),v['Municipality']):int(v['Ontario workbook row']) for v in read('earlier.csv')}
 fields={1010:'start_surplus',1099:'capital',1299:'other',1301:'remeasurement',1410:'change',1420:'opening',1421:'oci',1422:'adjustment',1423:'restated',9910:'closing'}
 observed={}
 seen=set()
 for year in range(2019,2026):
  for row,id,line,value,name in source(folder,year):
   k=year,id
   check(index[k]['name']==name,(name,k))
   target=observed.setdefault(k,{})
   check(line not in target,(k,line))
   target[line]=value
   if line==1421 and value:
    check(rows[year,name]==row,(k,row));seen.add((year,name))
 check(observed.keys()==index.keys() and seen==rows.keys(),'coverage')
 for k,v in observed.items():
  check((1301 in v)==(k[0]>=2023),('form',k))
  for n,field in fields.items():
   raw=v.get(n,v[1420] if n==1423 and k[0]<2022 else Decimal(0))
   check(abs(raw-Decimal(index[k][field]))<=Decimal('.005'),(k,n,field))
 print('All seven source hashes, 3,009 filings, 10 fields per return and 27 workbook locations match.')
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Supply the directory containing the seven original Schedule 53 ZIPs, or the archive containing those ZIPs.')
 main(Path(sys.argv[1]))
