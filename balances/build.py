"""Offline reconstruction. With --write, rebuild the study files in this directory."""
from pathlib import Path
import csv,io,json,hashlib,sys
from decimal import Decimal as D
from collections import Counter
base=Path(__file__).resolve().parent
def check(x,s):
 if not x:raise ValueError(s)
def money(x):
 n=D(x)*100
 check(n==int(n),x)
 return int(n)
def dollars(x):return format(D(x)/100,'.2f')
def load(name,checksum):
 data=(base/name).read_bytes()
 check(hashlib.sha256(data).hexdigest()==checksum,name+' changed')
 return list(csv.DictReader(io.StringIO(data.decode('utf8'))))
src=load('sources.csv','7a74bdb08b4e602c406cd955473b3ece2b16796dd47bac803711c56156e3d42c')
obs=load('returns.csv','66d889a0c7199964d7cea7432d67e5a056d3fe8ae9607561f260656669c5fff9')
F='revenue change opening adjustment restated oci closing assets liabilities net_assets'.split()
A={}
for r in obs:
 k=int(r['year']),int(r['id'])
 check(k not in A,k)
 m={a:money(r[a]) for a in F}
 check(m['assets']-m['liabilities']==m['net_assets'] and m['revenue']>0,k)
 check(m['restated']==m['opening']+m['adjustment'],k)
 check(m['restated']+m['change']+m['oci']==m['closing'],k)
 A[k]=dict(name=r['name'],tier=r['tier'],**m)
check(len(A)==3009,'row count')
columns='year mun_id municipality tier prior_70 closing_70 endpoints annual_1410 carry_1420_less_prior_53 adjustment_1422 oci_1421 prior_53_less_70 current_70_less_53 difference revenue opposite_signs both_over_1pct'.split()
out=[]; stats=[]
for (year,mid),a in sorted(A.items()):
 b=A.get((year-1,mid))
 if not b:continue
 prior=b['net_assets'];end=a['net_assets'];delta=end-prior;reported=a['change']
 pieces=[a['opening']-b['closing'],a['adjustment'],a['oci'],b['closing']-prior,end-a['closing']]
 check(delta-reported==sum(pieces),(year,mid))
 flip=int(delta*reported<0)
 test=int(bool(flip) and 100*min(abs(delta),abs(reported))>a['revenue'])
 out.append([year,mid,a['name'],a['tier'],prior,end,delta,reported,*pieces,delta-reported,a['revenue'],flip,test])
def summary(data):
 return [len(data),sum(abs(r[13])>100 for r in data),sum(r[15] for r in data),sum(r[6]<0<r[7] for r in data),sum(r[7]<0<r[6] for r in data),sum(r[16] for r in data)]
for y in range(2020,2026):
 d=[r for r in out if r[0]==y]
 stats.append([y,*summary(d)])
check(summary(out)==[2565,471,75,66,9,58],'total')
check(sum(r[15] for r in out if abs(r[9])>100)==63,'prior')
check(sum((r[6]-r[11]-r[12])*r[7]<0 for r in out)==75,'Schedule 53 sensitivity')
full=Counter(k for y,k in A)
bal=[r for r in out if full[r[1]]==7]
print('Balanced panel',summary(bal))
print('Year, pairs, above $1, reversals, negative to positive, positive to negative, both >1%',stats)
check(all(min(abs(r[6]),abs(r[7]))>100 for r in out if r[15]),'tiny amounts')
check(all(r[15]==int((r[6]-r[11]-r[12])*r[7]<0) for r in out),'membership')
cases={(r[0],r[1]):r for r in out}
def case(mid):return [D(i)/100 for i in cases[2023,mid][4:14]]
check(case(25005)==[299455023,93325645,-206129378,51703637,-257833015,0,0,0,0,-257833015],'Hamilton')
check(case(30012)==[412147843,351330743,-60817100,42844613,0,-103661713,0,0,0,-103661713],'Kitchener')
check(299455-257833==41622 and 41622+51706==93328,'Hamilton, thousands')
check(75336969-75530531==-193562 and 132186313-132650726+28925532-27908681==552438,'Kitchener comparatives')
check(-193562-552438==-(3044465-2298465)==-746000,'Kitchener residual')
check(412147843-102915713-746000==308486130 and 308486130+42688949+155664==351330743,'Kitchener statement')
def table(header,rows):
 s=io.StringIO(newline='');w=csv.writer(s,lineterminator='\n')
 w.writerow(header);w.writerows(rows);return s.getvalue()
def output(name,s):
 p=base/name
 if '--write' in sys.argv:p.write_bytes(s.encode('utf8'))
 else:check(p.read_bytes()==s.encode('utf8'),'changed output '+name)
output('pairs.csv',table(columns,[r[:4]+list(map(dollars,r[4:15]))+r[15:] for r in out]))
output('years.csv',table(['year','pairs','over_one_dollar','reversals','down_to_up','up_to_down','both_above_one_percent'],stats))
# Hold the closing balance fixed. Change the starting balance alone.
# Benchmark is the change in the same year's return, not an audited figure.
study=[]
for r in out:
 year,mid,name=r[:3]
 opening=A[year,mid]['restated']
 check(r[4]+r[11]+r[8]+r[9]==opening,(mid,year,'opening identity'))
 starts=[r[4],r[4]+r[9],opening]
 estimates=[r[5]-v for v in starts]
 flips=[int(x*r[7]<0) for x in estimates]
 gaps=[int(abs(x-r[7])>100) for x in estimates]
 check(all(estimates) and r[7] and flips[0]==r[15],(mid,year,'direction'))
 study.append([year,mid,name,r[5],r[7],*starts,*estimates,*flips,*gaps])
counts=[sum(x[k] for x in study) for k in range(11,17)]
check(counts==[75,14,0,471,139,18],'starting-point comparison')
check([(x[0],x[1]) for x in study if not x[11] and x[12]]==[(2022,42059)],'Owen Sound')
check(sum(x[12] and x[11] for x in study)==13,'unresolved sign changes')
check(len({x[1] for x in study if x[11]})==70,'municipalities')
check(sum(r[15] and abs(r[9])>100 for r in out if r[0]==2023)==46,'2023')
check(max(out,key=lambda r:abs(r[13]))[:2]==[2023,25005],'largest discrepancy')
check(summary(bal)==[2208,394,66,61,5,51],'balanced subsample')
check(all(r[9]==0 for r in out if r[0]<2022),'earlier formats')
print('Opposite signs / differences above $1 by starting point',counts)
output('start-test.csv',table(
 'year mun_id municipality closing_70 annual_1410 prior_close prior_plus_1422 restated_opening change_old change_partial change_restated opposite_old opposite_partial opposite_restated gap_over_dollar_old gap_over_dollar_partial gap_over_dollar_restated'.split(),
 [r[:3]+list(map(dollars,r[3:11]))+r[11:] for r in study]))
template=(base/'study.tpl').read_text(encoding='utf8')
for name,data in [('PAIRS',out),('YEARS',stats),('FIELDS',columns),('BAL',summary(bal))]:
 template=template.replace('@@'+name+'@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
for r in csv.DictReader((base/'cities.csv').open(encoding='utf8')):template=template.replace('@@'+r['file']+'@@',r['url'])
check('@@' not in template,'template field')
output('index.html',template)
print('All identities, both case studies, sensitivity and outputs verified.')

