"""Compare every input used in the bridge with Ontario's archived files (openpyxl).
Pass the path to Ontario source files.zip. Optional --cities DIR checks downloaded PDFs (PyMuPDF)."""
import argparse,csv,hashlib,io,zipfile
from pathlib import Path
from decimal import Decimal as D
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).resolve().parent
def check(cond,msg):
 if not cond: raise ValueError(str(msg))
def rawcheck(bundle):
 import openpyxl
 index={a['name']:a for a in csv.DictReader((base/'sources.csv').open(encoding='utf8'))}
 data={(int(a['year']),int(a['id'])):a for a in csv.DictReader((base/'returns.csv').open(encoding='utf8'))}
 def one(task):
  year,sch=task
  cols={53:{1410:'change',1420:'opening',1421:'oci',1422:'adjustment',1423:'restated',9910:'closing'},70:{9945:'net_assets',9930:'assets',9940:'liabilities'},10:{9910:'revenue'}}[sch]
  stem='VIEWFIR%d-%02d'%(year,sch)
  with zipfile.ZipFile(bundle) as z: b=z.read(stem+'.zip')
  check(hashlib.sha256(b).hexdigest()==index[stem+'.zip']['sha256'],stem)
  with zipfile.ZipFile(io.BytesIO(b)) as z: doc=openpyxl.load_workbook(io.BytesIO(z.read(stem+'.xlsx')),read_only=True,data_only=True)
  it=doc.worksheets[0].iter_rows(min_row=5,values_only=True)
  h=next(it);col=h.index(str(sch)+' xxxx 01'); line=h.index('Line'); ident=h.index('MunID');yr=h.index('Year')
  seen={}
  for r in it:
   if str(r[yr])!=str(year) or r[line] not in cols: continue
   k=(year,int(r[ident]));field=cols[r[line]]
   check((k,field) not in seen,(k,field))
   check(data[k]['name']==str(r[h.index('Municipality')]).strip(),k)
   if r[col] is not None: seen[k,field]=D(str(r[col])).quantize(D('.01'))
  doc.close()
  for k,a in data.items():
   if k[0]!=year:continue
   for f in cols.values():
    val=seen.get((k,f))
    if val is None and f in ('oci','adjustment'):val=D(0)
    if val is None and f=='restated' and year<2022:val=seen[k,'opening']
    check(val==D(a[f]),(k,f,val,a[f]))
  return stem,len(seen)
 with ThreadPoolExecutor(2) as pool:
  for stem,n in pool.map(one,[(y,s) for y in range(2019,2026) for s in [53,70,10]]): print(stem,n,flush=True)
 print('All 21 archives matched the reference extracts.')
def cities(folder):
 import pymupdf as fitz
 for row in csv.DictReader((base/'cities.csv').open(encoding='utf8')):
  path=folder/row['file']
  check(hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],row['file'])
  with fitz.open(path) as doc:
   for group in row['checks'].split('|'):
    page,nums=group.split(':')
    text=' '.join(doc[int(page)-1].get_text().split())
    for n in nums.split():check(n in text,(row['file'],page,n))
  print(row['file'],'matches, cited figures found')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('bundle',type=Path,nargs='?');p.add_argument('--cities',type=Path)
 args=p.parse_args()
 if not args.bundle and not args.cities:p.error('Pass a source archive or --cities DIR')
 if args.cities:cities(args.cities)
 if args.bundle:rawcheck(args.bundle)
