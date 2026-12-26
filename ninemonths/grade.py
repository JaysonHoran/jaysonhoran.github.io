"""Score the saved Q3 estimates from local SEC Company Facts JSON. No network access."""
from engine import *
import argparse,re
def grade(r,d,cutoff):
    if int(r['cik'])!=int(d['cik']):raise ValueError('Company identifier mismatch')
    now={k:r['now9_'+k] for k in ['a','b','filed','id']}
    annual=reports(d,cutoff).get((True,now['a']))
    if not pair(now,annual) or annual['cap']<int(r['now9_cap']):return
    if not re.fullmatch(r'\d{10}-\d\d-\d{6}',annual['id']):raise ValueError('Unexpected accession format')
    annual_net=annual['net'];old=int(r['flat'])
    return dict(ticker=r['ticker'],q3_id=now['id'],annual_id=annual['id'],annual_filed=annual['filed'],annual_net=annual_net,
        carry_error=annual_net-int(r['carry']),annualized_error=round(annual_net-int(r['linear3'])/3,2),
        reversed_direction=(annual_net-old)*int(r['ytd_delta'])<0)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files',type=Path,nargs='+',help='One or more SEC Company Facts JSON files')
    ap.add_argument('--out',type=Path,required=True,help='New CSV path, never overwritten')
    args=ap.parse_args()
    with (root/'Fixed inputs.csv').open(encoding='utf8',newline='') as f:fixed=list(csv.DictReader(f))
    results=[];seen=set()
    for p in args.files:
        d=json.loads(p.read_bytes());cik=int(d['cik'])
        if cik in seen:raise ValueError('Supply only one snapshot per issuer')
        seen.add(cik)
        mini={'facts':{t:[x for x in d['facts'].get('us-gaap',{}).get(t,{}).get('units',{}).get('USD',[]) if x.get('start') and x.get('form')=='10-K' and x.get('fp')=='FY'] for t in TAGS},'cik':cik}
        for r in fixed:
            if int(r['cik'])==cik:
                match=grade(r,mini,date.today().isoformat())
                if match:results.append(match)
    if results:
        with args.out.open('x',encoding='utf8',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=list(results[0]));wr.writeheader();wr.writerows(results)
    print(len(results),'matched annual results for',len(seen),'supplied issuers. The fixed input records are unchanged.')
if __name__=='__main__':main()
