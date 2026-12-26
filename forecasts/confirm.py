"""Verify the exact files and signed timestamp. No online access or additional Python packages."""
from pathlib import Path
import subprocess, shutil, sys, hashlib, os, re
base=Path(__file__).resolve().parent
proof=base/'timestamp'
openssl=shutil.which('openssl')
if not openssl and sys.platform=='win32':
 exe=Path(os.environ['ProgramFiles'])/'Git/usr/bin/openssl.exe'
 if exe.is_file():openssl=str(exe)
def require(value,msg):
 if not value:raise SystemExit(msg)
def run(*args):
 p=subprocess.run([openssl,*args],cwd=proof,capture_output=True)
 require(p.returncode==0,'Verification failed. '+p.stderr.decode(errors='replace')[:380])
 return p.stdout.decode('utf8','replace')
expected={'README.md','pending.csv','q4-forecasts.csv','score_next.py'}
for row in (proof/'freeze.sha256').read_text(encoding='ascii').splitlines():
 digest,name=row.split('  ',1)
 require(name in expected and re.fullmatch('[a-f0-9]{64}',digest),'Unexpected manifest entry.')
 expected.remove(name)
 require(hashlib.sha256((base/name).read_bytes()).hexdigest()==digest,'Changed file: '+name)
require(not expected,'Missing forecast files.')
print('All four files match the original manifest.')
require(openssl,'OpenSSL with RFC 3161 support is needed for the signature check.')
root=run('x509','-noout','-fingerprint','-sha256','-in','freetsa-ca.crt').split('=')[-1].strip().replace(':','').upper()
require(root=='A6379E7CECC05FAA3CBF076013D745E327BBBAA38C0B9AF22469D4701D18AABC','Unexpected certificate fingerprint.')
for opt,filename in [('-data','freeze.sha256'),('-queryfile','forecast.tsq')]:
 run('ts','-verify','-in','forecast.tsr',opt,filename,'-CAfile','freetsa-ca.crt')
reply=run('ts','-reply','-in','forecast.tsr','-text')
print('Signature, digest and request verified against the included FreeTSA root.')
print(next(line.strip() for line in reply.splitlines() if line.strip().startswith('Time stamp:')))
