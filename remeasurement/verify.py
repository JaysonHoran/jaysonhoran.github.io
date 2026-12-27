"""Reproduce the two Schedule 53 calculations using the archived return extract."""
from pathlib import Path
import csv,hashlib,io,json
from collections import Counter,defaultdict
from decimal import Decimal as D
base=Path(__file__).parent
def check(condition,reason):
 if not condition:raise ValueError(reason)
def read(name):
 return list(csv.DictReader(io.StringIO(((base.parent/'balances'/name if name in ('returns.csv','sources.csv') else base/name)).read_text('utf-8-sig'))))
def cash(x):
 v=D(x)*100
 check(v==int(v),'not an integer number of cents')
 return int(v)
def dollars(x):return format(D(x)/100,'.2f')
def run():
 check(hashlib.sha256((base.parent/'balances'/'returns.csv').read_bytes()).hexdigest()=='66d889a0c7199964d7cea7432d67e5a056d3fe8ae9607561f260656669c5fff9','source changed')
 data=read('returns.csv')
 keys=set()
 cases=[];all_old={};annual=defaultdict(Counter)
 for v in data:
  k=(int(v['year']),v['id']);y=k[0];tag=(y,v['name'])
  check(k not in keys,k);keys.add(k)
  change,amount,prior,closing,old,cap,other,surplus=[cash(v[a]) for a in 'change remeasurement restated closing oci capital other start_surplus'.split()]
  check(surplus+cap+other+amount==change,k)
  check(prior+change+old==closing,k)
  check((amount==0) if y<2023 else (old==0),k)
  if old:all_old[tag]=old
  if tag==(2019,'East Gwillimbury T'):
   check((prior,change,old,closing)==(3215238700,633651800,2088076100,5936966600),k)
   check(32152387+20880761==53033148 and 59369666-53033148==6336518 and 22501267-1620506==20880761,k)
  if tag==(2019,'Norfolk County'):check(change==-474351800 and change+old==134805700,k)
  annual[y].update(rows=1,amount=abs(amount),signed=amount,older=abs(old),n=int(amount!=0),sign=int(change*(change+amount)<0))
  if amount:
   cases.append([y,v['name'],v['id'],dollars(change),dollars(amount),dollars(change+amount),int(change*(change+amount)<0)])
 before=sum((annual[y] for y in annual if y<=2022),Counter())
 # Counter addition drops negatives. Use a direct sum for signed amounts.
 later=[sum(annual[y][k] for y in annual if y>=2023) for k in ('rows','n','amount','signed','sign')]
 check(len(data)==3009 and before['rows']==1776 and later==[1233,272,104001047200,73114695200,7],later)
 check(len(all_old)==27 and sum(abs(n)>100 for n in all_old.values())==26 and sum(abs(n) for n in all_old.values() if abs(n)>100)==5757302700,all_old)
 audit=read('earlier.csv')
 check(len(audit)==len(all_old) and {(int(e['Year']),e['Municipality']):cash(e['Line 1421']) for e in audit}==all_old,'earlier entries')
 hit=[e for e in audit if e['Signed match']=='Yes']
 check(all(cash(e['Line 1421'])==cash(e['Statement amount']) and e['Source'].startswith('https://') for e in hit),'statement transcriptions')
 later_rows=read('later.csv')
 check(cases==[[int(e['Year']),e['Municipality'],e['ID'],e['Reported 1410'],e['Already in 1410'],e['Counted twice'],int(e['Direction reversed'])] for e in later_rows],'sensitivity file')
 groups=Counter()
 for e in audit:groups[e['Municipality']]+=abs(cash(e['Line 1421']))
 selected={m for m,total in groups.items() if total>=100000000}
 check(len(selected)==4 and len(hit)==13 and hit==[e for e in audit if e['Municipality'] in selected],'selection')
 check(sum(abs(cash(e['Line 1421'])) for e in hit)==5662322400,'matched total')
 check(len({k[2] for k in cases if k[6]})==5,'municipalities')
 for e in later_rows:
  a,b=cash(e['Reported 1410']),cash(e['Already in 1410'])
  check((a-b,int(a*(a-b)<0))==(cash(e['Left out']),int(e['Reversed if left out'])),e)
 check(sum(int(e['Reversed if left out']) for e in later_rows)==5,'omissions')
 page=(base/'index.html').read_text('utf8')
 decoder=json.JSONDecoder()
 check(decoder.raw_decode(page.split('const cases=',1)[1])[0]==cases,'browser scenarios')
 display=decoder.raw_decode(page.split(',old=',1)[1])[0]
 check([[str(x) for x in row] for row in display]==[list(e.values()) for e in audit],'browser references')
 print('Verified 3,009 returns and both identities. Of 1,233 later filings, 272 have remeasurements and seven change direction if counted twice.')
 print('Older entries over $1 with a statement cross-reference:',sum(abs(cash(e['Line 1421']))>100 for e in hit))
 print('All arithmetic uses integer cents. Classifications and references require human source review.')
if __name__=='__main__':run()
