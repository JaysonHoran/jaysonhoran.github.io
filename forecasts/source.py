"""Read specific issuer release formats. Intended for the linked reports only.
Optional verification uses lxml for HTML and pymupdf for TSMC PDFs.
"""
import re,calendar,datetime,math
from lxml import html
import pymupdf
DATES=r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}, 20\d\d|20\d\d-\d\d-\d\d'
def date(s):
    if '-' in s:return s
    mon,d,y=s.replace(',','').split()
    return datetime.date(int(y),list(calendar.month_abbr).index(mon[:3]),int(d)).isoformat()
def parse(company,slot,body):
    y=int(slot[:4]); q=int(slot[-1])
    if company=='TSM':
        with pymupdf.open(stream=body,filetype='pdf') as doc:t=doc[0].get_text()
    else:
        root=html.fromstring(body.decode('utf-8','replace'))
        for e in root.xpath('//style|//script|//noscript'): e.drop_tree()
        t=' '.join(root.itertext())
    t=" ".join(t.split()).replace('–','-').replace('−','-').replace('‑','-')
    def hit(p,flag=''):
        m=re.search(p,t,re.I)
        if not m:raise ValueError(flag or p[:70])
        return m
    def num(s):return float(s.replace(',',''))
    def pair(p,scale):
        a,b=hit(p,'guidance').groups()
        return num(a)*scale,num(b)*scale
    t=re.sub(r'(\d, )2 (02\d)\b',r'\g<1>2\2',t)
    released=date(hit(DATES,'release').group())
    prior=None
    end=datetime.date(y,q*3,calendar.monthrange(y,q*3)[1]).isoformat()
    if company=='NVDA':
        m=hit(r'CONSOLIDATED STATEMENTS OF INCOME.{0,310}?Revenue \$ ?([\d,]+) \$ ?([\d,]+)','NVDA actual')
        actual,prior=num(m[1]),num(m[2])
        end=date(hit(r'quarter ended ('+DATES+r')','NVDA end')[1])
        m=hit(r'Revenue is expected to be \$([\d.]+) billion, plus or minus (two|2|3)(?:%| percent)','NVDA guide')
        mid=num(m[1])*1000; w=mid*(3 if m[2]=='3' else 2)/100
        low,high=mid-w,mid+w
    if company=='TSM':
        actual=num(hit(r'In US dollars,.*?revenue was (?:US)?\$([\d.]+) billion','TSM actual')[1])*1000
        low,high=pair(r'Revenue is expected to be between US\$([\d.]+) billion and US\$([\d.]+) billion',1000)
    if company in ('AMD','MRVL','INTC'):
        line=hit(r'Net revenue ((?:\$ ?[\d,.]+ ){2,6})Cost of (?:goods sold|sales|revenue)','income')
        amounts=[num(a) for a in re.findall(r'[\d,.]+',line[1])]
        actual=amounts[0]
        dates=re.findall(DATES,t[max(0,line.start()-178):line.start()])
        end=date(dates[0])
        prior=amounts[1 if date(dates[1])[:4]!=end[:4] and (datetime.date.fromisoformat(end)-datetime.date.fromisoformat(date(dates[1]))).days>300 else 2]
        if company=='MRVL' and slot=='2021Q4':
            assert 'in thousands' in t[line.start()-240:line.start()].lower()
            actual/=1000;prior/=1000
        if company=='AMD':
            m=hit(r'expects revenue to be approximately \$([\d.]+) billion,? plus or minus (?:\$([\d.]+) million|([\d.]+)%)','AMD guide')
            mid=num(m[1])*1000;w=num(m[2]) if m[2] else mid*num(m[3])/100
            low,high=mid-w,mid+w
        if company=='INTC':
            m=hit(r'Business Outlook.{0,500}?Revenue (?:\(\$B\) )?\$ ?([\d.]+)(?:\s*-\s*\$?([\d.]+))?(?: billion| Gross margin)','intel guide')
            low=num(m[1])*1000;high=num(m[2] or m[1])*1000
        if company=='MRVL':
            m=hit(r'Net revenue is expected to be \$([\d,.]+) (billion|million) \+/- ([\d.]+)%','MRVL guidance')
            mid=num(m[1])*(1000 if m[2]=='billion' else 1);w=mid*num(m[3])/100
            low,high=mid-w,mid+w
    if company=='AMZN':
        m=hit(r'Total net sales ([\d,]+) ([\d,]+) [\d, ]*Operating expenses','AMZN actual')
        actual,prior=num(m[2]),num(m[1])
        low,high=pair(r'Net sales are expected to be between \$([\d.]+) billion and \$([\d.]+) billion',1000)
    if company=='META':
        m=hit(r'Revenue \$ ?([\d,]+) \$ ?([\d,]+) (?:\$ ?[\d,]+ )*Costs and expenses','META actual')
        actual,prior=num(m[1]),num(m[2])
        low,high=pair(r'revenue to be in the range of \$([\d.]+)\s*-\s*\$?([\d.]+) billion',1000)
    if company=='NET':
        m=hit(r'Revenue \$ ?([\d,]+) \$ ?([\d,]+) (?:\$ ?[\d,]+ )*Cost of revenue','NET actual')
        actual,prior=num(m[1])/1000,num(m[2])/1000
        low,high=pair(r'Total revenue of \$([\d,.]+) to \$([\d,.]+) million',1)
    if company in ('LULU','FIVE'):
        m=hit(r'Net (?:revenue|sales) \$ ?([\d,]+) \$ ?([\d,]+) (?:\$ ?[\d,]+ )*Costs? of goods sold','retail actual')
        actual,prior=num(m[1])/1000,num(m[2])/1000
        m=hit(r'(?:net revenue to be in the range of|Net sales (?:are expected to be in the range of )?)\s*\$([\d.,]+) (billion|million) to \$([\d.,]+) (billion|million)','retail guide')
        low,high=[num(m[j])*(1000 if m[j+1].lower()=='billion' else 1) for j in (1,3)]
        dates=[date(x) for x in re.findall(DATES,t)]
        end=next(d for d in dates if 19<=(datetime.date.fromisoformat(released)-datetime.date.fromisoformat(d)).days<=68 and datetime.date.fromisoformat(d).weekday()>=5)
    return dict(ended=end,released=released,actual=round(actual,5),prior=prior,low=round(low,5),high=round(high,5))

