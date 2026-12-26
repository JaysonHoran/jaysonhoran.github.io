"""Optional cross-check of frozen inputs with original issuer releases. No files are overwritten."""
from source import parse
from pathlib import Path
import csv,sys,time,urllib.request
from urllib.parse import urlparse
from argparse import ArgumentParser
cli=ArgumentParser()
cli.add_argument('--local',type=Path,help='Read local copies named e.g. amd2024Q2 without an extension (common slot).')
cli.add_argument('--symbol',help='Limit to one ticker')
opt=cli.parse_args()
problems=0
seen=0
allowed={'www.intc.com','investor.marvell.com','ir.amd.com','ir.aboutamazon.com','investor.fivebelow.com','nvidianews.nvidia.com','investor.tsmc.com','investor.atmeta.com','corporate.lululemon.com','cloudflare.net'}
for row in csv.DictReader(Path(__file__).with_name('releases.csv').open(encoding='utf8')):
    sym,slot,url=row['symbol'],row['slot'],row['url']
    if opt.symbol and sym!=opt.symbol.upper():continue
    seen+=1
    try:
        if opt.local:
            b=(opt.local/(sym.lower()+slot)).read_bytes()
        else:
            if urlparse(url).scheme!='https' or urlparse(url).hostname not in allowed:raise ValueError('Unexpected source URL')
            time.sleep(1)
            request=urllib.request.Request(url,headers={'User-Agent':'Financial reporting study (public reports; low-volume research)'})
            with urllib.request.urlopen(request,timeout=30) as f:b=f.read()
        observed=parse(sym,slot,b)
        for key,v in observed.items():
            target=row[key]
            if (isinstance(v,(float,int)) and abs(v-float(target))>1e-6) or (not isinstance(v,(float,int)) and (v or '')!=target):
                raise ValueError(str((key,v,target)))
    except Exception as e:
        print(sym,slot,type(e).__name__,e)
        problems+=1
print('Checked',seen,'releases;',problems,'require review.')
sys.exit(int(bool(problems) or not seen))

