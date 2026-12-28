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


def test_variants(sql):
    # Replace only the sample data. Keep the cutoff and the complete reconciliation.
    start = sql.index(' VALUES', sql.index('events('))
    end = sql.index('\n),', start)
    db.execute('CREATE TABLE fixture(book,id,ver,received,state,party,delivery,units,cents)')
    query = sql[:start] + ' SELECT * FROM fixture' + sql[end:]

    def event(book, *, ver=1, received='16:00', state='Live', party='North',
              day='2027-01-04', units=1, cents=5000):
        return (book, 110, ver, received, state, party, day, units, cents)

    def expect(result, amounts, *events):
        db.execute('DELETE FROM fixture')
        db.executemany('INSERT INTO fixture VALUES (?,?,?,?,?,?,?,?,?)', events)
        row, = run(query)
        actual = row['desk_cents'], row['ledger_cents']
        check(row['result'] == result and actual == amounts, (events, row))
        check(all(x is None or type(x) is int for x in actual), 'integer cents')
        return row

    desk, ledger = event('Desk'), event('Ledger')
    expect('Price', (5000, 5001), desk, event('Ledger', cents=5001))
    expect('Units Price', (5000, 5000), desk, event('Ledger', units=2, cents=2500))
    expect('Ledger only', (0, 5000), ledger)
    expect('Both void', (0, 0), event('Desk', state='Void'), event('Ledger', state='Void'))
    expect('Invalid state', (None, 5000), event('Desk', state=None), ledger)
    expect('Incomplete', (None, 5000), event('Desk', units=None), ledger)
    expect('Incomplete', (5000, 5000), desk, event('Ledger', party=' '))
    expect('Incomplete', (5000, 5000), desk, event('Ledger', day=''))
    expect('Invalid amount', (None, None), event('Desk', units='abc'), event('Ledger', units='abc'))
    expect('Invalid amount', (5000, None), desk, event('Ledger', cents=1.5))
    expect('Invalid amount', (None, 5000), event('Desk', units=2**62, cents=2), ledger)
    limit = 2**63 - 1
    expect('Price', (limit, limit-1), event('Desk', cents=limit), event('Ledger', cents=limit-1))

    expect('Ambiguous version', (None, 5000), desk, desk, ledger)
    tie = expect('Ambiguous version', (5000, None), desk, ledger, event('Ledger', state='Void'))
    check(tie['ledger_copies'] == 2 and tie['ledger_version'] == 1, 'tie diagnostics')
    for field in ('state', 'party', 'day', 'units', 'price'):
        check(tie['ledger_' + field] is None, 'ambiguous ' + field)
    # Two stale copies and a message one minute too late cannot displace version 2.
    expect('Matched', (5000, 5000), desk, desk, ledger, event('Desk', ver=2, received='15:59'),
           event('Desk', ver=3, received='16:01', cents=5001))


a = (root / 'Reconcile.sql').read_text('utf8')
answer = {'early': run(a), 'late': run(a.replace("VALUES ('16:00')", "VALUES ('16:01')"))}
for k, n in [('early', 6), ('late', 5)]:
    data = answer[k]
    check(len(data) == 9 and sum(row['result'] != 'Matched' for row in data) == n, k)
    for side in ['desk', 'ledger']:
        check(sum(r[side + '_cents'] for r in data) == 6000000 and sum(r[side + '_state'] == 'Live' for r in data) == 8, side)
    delta = {r['id']: r['ledger_cents'] - r['desk_cents'] for r in data}
    check({i: d for i, d in delta.items() if d} == {101: 100000, 102: -100000, 104: 500000, 105: -500000}, 'amounts')
    check(sum(map(abs, delta.values())) == 1200000 and sum(delta.values()) == 0, 'offsets')
    terms = [r['id'] for r in data if not delta[r['id']] and r['result'] != 'Matched']
    check(terms == ([103, 109] if k == 'early' else [103]), 'terms only')
    check(data[5]['desk_units'] == 170 and data[5]['result'] == 'Matched', 'stale transmission')
check([x['id'] for x, y in zip(answer['early'], answer['late']) if x != y] == [109], 'late change')
test_variants(a)
if globals().get('build'):
    (root / 'answers.json').write_text(json.dumps(answer, indent=2), encoding='utf8')
else:
    check(answer == json.loads((root / 'answers.json').read_text('utf8')), 'saved results')
    text = (root / 'index.html').read_text('utf8')
    data, _ = json.JSONDecoder().raw_decode(text.split('const answers=', 1)[1])
    check(answer == data, 'browser results')
    messages, _ = json.JSONDecoder().raw_decode(text.split('const messages=', 1)[1])
    source = a.split(',\nvisible AS', 1)[0] + ' SELECT * FROM events ORDER BY received,book,id'
    check(messages == run(source) and len(messages) == 21, 'browser messages')
print('Reconciled both snapshots. Offset, cutoff, duplicate and valuation checks passed.')
