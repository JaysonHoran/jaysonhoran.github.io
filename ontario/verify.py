"""Offline tests for the 2019–25 Ontario extract. Python 3, no packages."""
import csv, hashlib
from decimal import Decimal as D
from collections import Counter
from pathlib import Path
root=Path(__file__).parent
def check():
    import compare
    compare.run()
    with (root/'returns.csv').open(encoding='utf8',newline='') as f:
        rows=[{k:(v if k in {'tier','name'} else D(v)) for k,v in row.items()} for row in csv.DictReader(f)]
    assert len(rows)==len({(x['year'],x['id']) for x in rows})==3009
    assert len({x['id'] for x in rows})==444
    def eq(a,b):assert abs(a-b)<=D('0.02'),(a,b)
    for v in rows:
        eq(v['gross']+v['transfers']+v['support'],v['net_cost'])
        eq(v['net_cost'],v['expense'])
        eq(v['revenue']-v['expense']+v['plus2030']+v['plus2040']+v['psab'],v['surplus'])
        eq(v['surplus'],v['start_surplus'])
        eq(v['start_surplus']+v['capital']+v['other']+v['remeasurement'],v['change'])
        eq(v['opening']+v['adjustment'],v['restated'])
        eq(v['restated']+v['change']+v['oci'],v['closing'])
        eq(v['assets']-v['liabilities'],v['net_assets'])
        eq(v['closing']-v['net_assets'],v['gap'])
        assert v['opposite']==int(v['surplus']>0 and v['change']<0)
    cases=[v for v in rows if abs(v['gap'])>1]
    assert cases==[v for v in rows if abs(v['support'])>1] and len(cases)==1
    v=cases[0]
    assert max(abs(x['gap']) for x in rows if x!=v)==D('0.51')
    assert v['closing']+v['support']==v['net_assets']
    # Vaughan cash-flow comparison. Excluding contributed assets from
    # surplus and acquisitions together leaves the annual movement intact.
    v21,v22=sorted((x for x in rows if x['id']==19028 and x['year'] in (2021,2022)),key=lambda x:x['year'])
    def components(a):
        residual=a['amortization']+a['loss']+a['proceeds']+a['other']
        assert a['surplus']+a['contributed']+a['purchases']+residual==a['change']
        return a['surplus']+a['contributed'],a['purchases'],residual
    assert components(v21)==(44123004,-88586340,92449712)
    assert components(v22)==(73239640,-189787037,85065149)
    assert tuple(x-y for x,y in zip(components(v22),components(v21)))==(29116636,-101200697,-7384563)
    assert v22['change']-v21['change']==-79468624
    surplus=[x for x in rows if x['surplus']>0]
    falls=[x for x in surplus if x['change']<0]
    assert (len(surplus),len(falls),len({x['id'] for x in falls}))==(2705,808,359)
    assert sum(x['change']-x['capital']>=0 for x in falls)==802
    for y in range(2019,2026):
        print(y, *[sum(x['year']==y for x in a) for a in [rows,surplus,falls]])
    print('All checks passed. One closing difference over one dollar.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    check()
