"""Recompute both trade-reconciliation snapshots with Python SQLite. No network access."""
from pathlib import Path
import json, sqlite3

root = Path(__file__).resolve().parent
db = sqlite3.connect(':memory:')
db.row_factory = sqlite3.Row


def check(ok, label):
    if not ok:
        raise ValueError(label)


def run(sql):
    return [dict(v) for v in db.execute(sql)]


a = (root / 'Reconcile.sql').read_text('utf8')
answer = {'early': run(a), 'late': run(a.replace("VALUES ('16:00')", "VALUES ('16:01')"))}
for k, n in [('early', 6), ('late', 5)]:
    data = answer[k]
    check(len(data) == 9 and sum(row['result'] != 'Matched' for row in data) == n, k)
    for side in ['desk', 'ledger']:
        check(sum(r[side + '_cents'] for r in data) == 6000000 and sum(r[side + '_state'] == 'Live' for r in data) == 8, side)
    check(data[5]['desk_units'] == 170 and data[5]['result'] == 'Matched', 'stale transmission')
check([x['id'] for x, y in zip(answer['early'], answer['late']) if x != y] == [109], 'late change')
key = "('Desk',101,1,'11:13','Live','North','2027-01-04',200,5000),"
dupe = run(a.replace(key, key + key))
check(dupe[0]['desk_cents'] is None and dupe[0]['desk_copies'] == 2, 'duplicate control')
if globals().get('build'):
    (root / 'answers.json').write_text(json.dumps(answer, indent=2), encoding='utf8')
else:
    check(answer == json.loads((root / 'answers.json').read_text('utf8')), 'saved results')
    text = (root / 'index.html').read_text('utf8')
    data, _ = json.JSONDecoder().raw_decode(text.split('const answers=', 1)[1])
    check(answer == data, 'browser results')
print('Reconciled both snapshots and duplicate safeguard.')
