"""Exact checks. Run with Python 3.10+ and Node 18+. No packages required."""
from fractions import Fraction
from math import comb
from pathlib import Path
from itertools import product
import json
import subprocess

HERE = Path(__file__).resolve().parent

def grid(n,k):
    """Compute prefix weights using a different arrangement of binomials."""
    den = comb(n,k)
    for t in range(n+1):
        row = {}
        for s in range(max(0,t+k-n),min(t,k)+1):
            cells,r = divmod(den*comb(k,s)*comb(n-k,t-s),comb(n,t))
            assert r == 0
            row[s] = (t+1)*cells
        yield row

def count_paths(rows,k,bound):
    """Work backward, counting acceptable continuations exactly."""
    rest = {k:1}
    for row in reversed(rows):
        rest = {s:rest.get(s,0)+rest.get(s+1,0) for s,x in row.items() if x>=bound}
    return rest.get(0,0)

def coverage():
    worst = (Fraction(1),0,0)
    count = tighter = 0
    with subprocess.Popen(["node","-e","const sh=require('./bounds.js'); "
                           "for(let i=0;i<=120;i+=2)console.log(JSON.stringify(sh.audit(i)));"],
                          cwd=HERE,stdout=subprocess.PIPE,text=True,encoding="utf-8") as js:
        for n in range(0,121,2):
            reported = json.loads(js.stdout.readline())
            assert len(reported)==n+1
            for k,info in enumerate(reported):
                count += 1
                cut,kept,total = map(int,info[:3])
                rows = list(grid(n,k))
                assert total == comb(n,k)
                assert count_paths(rows,k,cut) == kept
                # The cutoff is maximal for this score, even with ties.
                assert 20*count_paths(rows,k,cut+1) < 19*total <= 20*kept
                assert cut > total//20
                tighter += int(kept < count_paths(rows,k,total//20+1))
                assert len(info[3]) == n+1
                for row,(a,b) in zip(rows,info[3]):
                    assert [s for s,x in row.items() if x>=cut] == list(range(a,b+1))
                worst = min(worst,(Fraction(kept,total),n,k))
        assert not js.stdout.readline()
        assert js.wait() == 0
    print(f"All {count:,} size and count pairs passed coverage and cutoff tests.")
    print(f"Strictly fewer surviving paths in {tighter:,} pairs than at the uncalibrated 1/20 cutoff.")
    f,n,k = worst
    print(f"Minimum exact survival {f} = {float(f):.8%} at N={n}, K={k}.")

def direct(n):
    # Derive cutoffs by sorting minima over every complete binary string.
    scores = [[] for _ in range(n+1)]
    for a in product((0,1),repeat=n):
        k = sum(a)
        u = [(t+1)*comb(t,sum(a[:t]))*comb(n-t,sum(a[t:])) for t in range(n+1)]
        scores[k].append(min(u))
    return [sorted(x)[len(x)//20] for x in scores]

def truth(n):
    """Brute force, pairing each full label string with every readable subset."""
    weights = [(1+((i*23+7)**2 % 1087)) * (1 if i%2 else -1) for i in range(n)]
    keys = [3**i for i in range(n)]
    bound = direct(n)
    groups = [[] for _ in range(3**n)]
    for labels in product((0,1), repeat=n):
        d = sum((1 if i%2 else -1)*x for i,x in enumerate(labels))
        v = sum(x*w for x,w in zip(labels,weights))
        k = d+n//2
        s = 0
        survives = True
        for i,x in enumerate(labels):
            s += x if i%2 else 1-x
            t = i+1
            if (t+1)*comb(t,s)*comb(n-t,k-s)<bound[k]:
                survives = False
                break
        # Each digit is either the known label plus one, or zero when hidden.
        codes = [0]
        for x,step in zip(labels,keys):
            codes.extend([a+step*(1+x) for a in codes])
        result = (d,v,survives)
        for code in codes:
            groups[code].append(result)
    return groups

def extrema(items):
    if not items:
        return [None]*4
    d,v,_ = zip(*items)
    return [min(d),max(d),min(v),max(v)]

def partial():
    count = pairs = 0
    with subprocess.Popen(["node","test.js","--table"],cwd=HERE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8") as js:
        for n in range(0,11,2):
            for code,items in enumerate(truth(n)):
                live = [x for x in items if x[2]]
                groups = {}
                for d,v,_ in live:
                    groups.setdefault(d,[]).append(v)
                exact = [n,code]+extrema(items)+extrema(live)
                for d,v in sorted(groups.items()):
                    exact.extend([d,min(v),max(v)])
                reported = json.loads(js.stdout.readline())
                assert reported == exact, (reported,exact)
                count += 1
                pairs += len(items)
        assert not js.stdout.readline()
        assert js.wait() == 0
    print(f"All {count:,} partial-label states matched brute force ({pairs:,} completions).")
    print("Checked logical and simultaneous bounds, including amounts at every feasible count.")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions to run the checks.")
    subprocess.run(["node","test.js"], cwd=HERE,check=True)
    partial()
    coverage()
