"""Reproduce the equal-size review lists. Reads the original case table without modifying it."""
import csv
from fractions import Fraction
from pathlib import Path

def check(ok):
    if not ok:
        raise ValueError('Unexpected input or result. This comparison uses the December 2026 edition.')

def read():
    with Path(__file__).with_name('cases.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if row['status'] != 'scored':
                continue
            # Work from year-to-date figures, independently of the supplied forecast columns.
            net = lambda prefix: int(row[prefix+'_op']) - int(row[prefix+'_cap'])
            delta = net('now9') - net('prev9')
            repeat = net('prev12') + delta
            pace = Fraction(net('now9') * 4, 3)
            denominator = abs(int(row['prev12_op']))
            check(denominator > 0)
            check(repeat == int(row['carry']) and 3*pace == int(row['linear3']))
            # Only this outcome calculation uses the later annual filing.
            reversal = (net('now12')-net('prev12')) * delta < 0
            check(str(reversal) == row['flip'])
            yield (row['now9_filed'][:4], row['now9_id'], abs(Fraction(delta,denominator)),
                   (repeat-net('prev12')) * (pace-net('prev12')) < 0, reversal)

def compare(rows):
    flagged = [r for r in rows if r[3]]
    ordered = sorted(rows, key=lambda r: (r[2],r[1]))
    n = len(flagged)
    check(0 < n < len(rows) and ordered[n-1][2] < ordered[n][2])
    small = ordered[:n]
    both = [r for r in small if r[3]]
    hits = lambda items: sum(r[4] for r in items)
    return len(rows), hits(rows), n, hits(flagged), hits(small), len(both), hits(both)

if __name__ == '__main__':
    data = list(read())
    check(len(set(row[1] for row in data)) == len(data))
    print('Group, cases, reversals, reviews per rule, disagreement hits, small-change hits, overlap, overlap hits')
    groups = [("Pooled", data, (734,73,128,32,39,54,22)),
              ("2015-20", [r for r in data if r[0] < '2021'], (307,32,55,11,20,17,8)),
              ("2021-26", [r for r in data if r[0] >= '2021'], (427,41,73,21,21,36,15))]
    for label,rows,expected in groups:
        result = compare(rows)
        check(result == expected)
        print(label, *result, sep=', ')
    annual = []
    for y in sorted(set(row[0] for row in data)):
        annual.append(compare([r for r in data if r[0]==y]))
        print(y, *annual[-1], sep=', ')
    total = tuple(map(sum, zip(*annual)))
    check(total == (734,73,128,32,36,48,21))
    print('Year by year', *total, sep=', ')
