"""Rebuild the comparison from the original cash inputs. Run python rank.py.
Add --write to save the CSV. No dependencies outside Python 3.10+.
Amounts are whole US dollars. Tied observations share a rank.
"""
from pathlib import Path
import csv, sys, io
root=Path(__file__).resolve().parent
with (root/'annual.csv').open(encoding='utf8',newline='') as f:
    rows=list(csv.DictReader(f))
ranked=[]
for r in rows:
    if not all(r[k] for k in ('cash','capex','paid')) or int(r['paid'])<=0:continue
    left=int(r['cash'])-int(r['capex'])
    before=max(0,-left)
    final=max(0,int(r['paid'])-left)
    if final:
        ranked.append(dict(ticker=r['symbol'],end=r['end'],operating_cash=int(r['cash']),asset_purchases=int(r['capex']),buybacks=int(r['paid']),gap_before=before,gap_total=final,gap_added=final-before,filing=r['filing']))
for r in ranked:
    for col in ['gap_total','gap_added']:
        r['rank_'+col]=1+sum(s[col]>r[col] for s in ranked)
ranked.sort(key=lambda r:(r['rank_gap_total'],r['ticker'],r['end']))
fields='ticker end rank_gap_total rank_gap_added operating_cash asset_purchases buybacks gap_before gap_total gap_added filing'.split()
if len(ranked)!=115 or sum(r['gap_before']>0 for r in ranked)!=20:
    raise ValueError('Unexpected number of shortfalls')
if [(r['ticker'],r['end'],r['gap_added'],r['rank_gap_added']) for r in ranked[:1]]!=[('ORCL','2026-05-31',95000000,100)]:
    raise ValueError('Unexpected Oracle result')
for ticker,yr,a,b in [('META','2022',5,3),('TMUS','2020',3,1)]:
    if [(r['rank_gap_total'],r['rank_gap_added']) for r in ranked if r['ticker']==ticker and r['end'].startswith(yr)]!=[(a,b)]:raise ValueError(ticker)
target=root/'ranks.csv'
s=io.StringIO()
w=csv.DictWriter(s,fields,lineterminator='\n')
w.writeheader()
w.writerows(ranked)
if '--write' in sys.argv:target.write_text(s.getvalue(),encoding='utf8',newline='')
if s.getvalue()!=target.read_text(encoding='utf8'):raise ValueError('Ranking differs from ranks.csv')
print('All 115 ranks agree. Oracle FY2026 is 1st by total gap and 100th by gap added.')
