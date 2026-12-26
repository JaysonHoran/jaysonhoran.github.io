"""Independent exact-dollar check for the offline payment puzzle, Python 3.10+."""
import itertools
import json
import re
from fractions import Fraction
from pathlib import Path

names = ["Steel", "Freight", "Tooling", "Film", "Labels", "Repairs", "Cartons", "Freight II",
         "Fittings", "Coating", "Cable", "Inspection"]
amounts = [28, 18, 22, 11, 7, 16, 23, 19, 31, 14, 24, 9]
rates = [23, 20, 18, 25, 30, 16, 20, 22, 19, 25, 24, 17]
early = [1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 7]
due = [5, 4, 3, 6, 4, 5, 7, 6, 8, 8, 9, 9]
receipts = [15, 39, 21, 63, 45, 89, 21, 69, 29]
expenses = [17, 12, 11, 13, 13, 15, 15, 11, 13]
payroll = [0, 35, 0, 35, 0, 35, 0, 35, 0]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def enumerate_plans(customer_week, opening=110000):
    net = [(inflow - costs - wages) * 1000 for inflow, costs, wages in zip(receipts,expenses,payroll)]
    net[customer_week - 1] += 40000
    baseline = opening + sum(net) - 1000 * sum(amounts)
    plans = {}
    for selection in itertools.product([False, True], repeat=12):
        cashflows = net.copy()
        saved = 0
        mask = 0
        for i, selected in enumerate(selection):
            week = early[i] if selected else due[i]
            discount = amounts[i] * rates[i] if selected else 0
            cashflows[week-1] -= 1000 * amounts[i] - discount
            saved += discount
            if selected:
                mask |= 1 << i
        path = list(itertools.accumulate(cashflows, initial=opening))
        require(path[-1] == baseline + saved, "cash flow identity")
        plans[mask] = (saved, min(path), path)
    require(len(plans) == 4096, "incomplete enumeration")
    return plans


def score(plans, floor=50000):
    feasible = {key for key, (_, low, _) in plans.items() if low >= floor}
    best = max(feasible or plans, key=lambda k: (
        (plans[k][0],plans[k][1],-k) if feasible else (plans[k][1],plans[k][0],-k)))
    rank = sorted(range(12),key=lambda i:-Fraction(rates[i], (1000-rates[i])*(due[i]-early[i])))
    chosen = 0
    for i in rank:
        if (chosen | (1 << i)) in feasible:
            chosen |= 1 << i
    return len(feasible), best, chosen if chosen in feasible else None


def check():
    html = Path(__file__).with_name("index.html").read_text(encoding="utf8")
    raw = json.loads(re.search(r"const raw=(.*?);", html).group(1))
    require(raw == dict(bills=list(map(list,zip(names,amounts,rates,early,due))), receipts=receipts,
                        expenses=expenses, payroll=payroll, late=40), "input mismatch")
    expected = [(534,2481,54481,2058),(240,2310,53966,1887),(135,1966,51040,1365),(118,1713,52137,1365)]
    for week, result in enumerate(expected,4):
        plans = enumerate_plans(week)
        count, best, ranked = score(plans)
        saved, low, _ = plans[best]
        require((count,saved,low,plans[ranked][0]) == result,"week "+str(week))
        print(f"Week {week}: {count} feasible, maximum CAD {saved}, ranked CAD {plans[ranked][0]}, lowest cash CAD {low}.")
    original = enumerate_plans(4)
    ontime = score(original)[1]
    delayed = enumerate_plans(5)[ontime]
    require(delayed[1] == delayed[2][4] == 33555 and delayed[2][-1] == original[ontime][2][-1], "cash timing")
    print("Without replanning, the week 4 close falls to CAD 33,555. Ending cash is unchanged.")
    plans = enumerate_plans(4,95000)
    count, best, _ = score(plans)
    topup = 50000 - plans[best][1]
    require(count == 0 and topup > 0 and score(plans,50000-topup)[0]>0 and score(plans,50001-topup)[0]==0, "funding gap")
    print(f"Shortage example: at least CAD {topup} more required at opening.")


if __name__ == "__main__":
    check()

