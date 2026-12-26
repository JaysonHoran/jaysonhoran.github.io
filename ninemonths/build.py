"""Render the single-file study and write the fixed set of unscored observations."""
from validate import *
import contextlib,re
if __name__=='__main__':
    data=read()
    rows=compute(data)
    write(rows,root/'cases.csv')
    log=io.StringIO()
    with contextlib.redirect_stdout(log):run(check(data))
    (root/'Checks.txt').write_text(log.getvalue(),encoding='utf8')
    print(log.getvalue())
    assert all(re.fullmatch(r'[A-Z0-9.-]+',r['ticker']) and not r['name'].lstrip().startswith(tuple('=@+-')) for r in rows)
    assert all(re.fullmatch(r'\d{10}-\d\d-\d{6}',r[label+'_id']) for r in rows for label in ['prev9','prev12','now9','now12'] if r[label+'_id'])
    template=(root/'template.html').read_text('utf8')
    (root/'index.html').write_text(template.replace('__DATA__',json.dumps(rows,separators=(',',':')).replace('<',r'\u003c')),encoding='utf8')
    pending=[{k:v for k,v in r.items() if v is not None} for r in rows if r['status']=='unscored']
    write(pending,root/'Fixed inputs.csv')
