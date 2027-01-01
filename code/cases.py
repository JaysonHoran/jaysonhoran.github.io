"""Portfolio examples. Line ranges refer to the unmodified source files in this repository."""
from typing import NamedTuple


class Example(NamedTuple):
    key: str
    label: str
    heading: str
    note: str
    table: tuple
    lines: tuple


class Study(NamedTuple):
    key: str
    name: str
    language: str
    source: str
    context: str
    title: str
    project: str
    examples: list


controls = [
    Study('trades', 'Trade reconciliation', 'SQL', 'controls/Reconcile.sql',
          'Fictional trades · CAD', 'How can two $60,000 ledgers disagree?', 'controls/', [
        Example('terms', 'Trade terms', 'Six trades need a closer look',
                'The differences on four trades total $12,000 before netting and $0 after. Two other trades match in dollars. The books disagree on the counterparty for trade 103 and the delivery date for trade 109.',
                (('At 16:00 UTC', 'Desk', 'Ledger'),
                 ('Active trades', '8', '8'), ('Trade 103', 'Bay', 'North'),
                 ('Trade 109', 'Jan 8', 'Jan 9'), ('Book total', '$60,000', '$60,000')), (80, 86)),
        Example('version', 'Version order', 'The older version arrived last',
                'The ledger shows 170 units for trade 106. Using the last message to arrive would create a false $500 difference at $50 per unit. I take the highest version available in each book at the cutoff.',
                (('Trade 106', 'Version', 'Units'),
                 ('Desk · 14:10', '2', '170'), ('Desk · 14:45', '1', '160'),
                 ('Ledger · 14:25', '2', '170'), ('Desk at cutoff', '2', '170')), (34, 40)),
        Example('cutoff', 'Cutoff', 'One minute changes the result',
                'The ledger corrected the delivery date on trade 109 at 16:01 UTC. I ran the same query at both cutoffs. Using the correction at 16:00 would hide an exception that was still open.',
                (('Trade 109', '16:00', '16:01'),
                 ('Desk date', 'Jan 8', 'Jan 8'), ('Ledger date', 'Jan 9', 'Jan 8'),
                 ('Open exceptions', '6', '5')), (34, 37))
    ]),
    Study('invoice', 'Invoice matching', 'SQL', 'close/Match.sql',
          'Fictional purchase order · CAD', 'When can I release a $3,600 accrual?', 'close/', [
        Example('match', 'Invoice hold', 'Only 30 visits remain to be billed',
                'The supplier billed us for 60 visits at $120 each. We signed off on 70 in December and already posted 40. I hold the invoice and accrue the cost of the 30 visits still missing from payables.',
                (('Test T01', 'Visits', 'Value'),
                 ('Accepted', '70', '$8,400'), ('Already posted', '40', '$4,800'),
                 ('New invoice', '60', '$7,200'), ('Accrual', '30', '$3,600')), (59, 65)),
        Example('posting', 'Posting', 'The liability stays until posting',
                'The supplier billed 60 visits. Correcting the bill to the 30 visits we still owe clears the hold. I keep the accrual until the payable posts. The expense stays at $8,400 either way.',
                (('December', 'Matched', 'Posted'),
                 ('Test', 'T02', 'T03'), ('New payable', '$0', '$3,600'),
                 ('Accrual', '$3,600', '$0'), ('Expense', '$8,400', '$8,400')), (72, 80)),
        Example('partial', 'Partial bill', 'Ten visits still need an accrual',
                'A corrected invoice for 20 visits passes the checks. If posting it cleared the entire accrual, December expenses would be $1,200 too low.',
                (('Test T05', 'Visits', 'Value'),
                 ('Unbilled at start', '30', '$3,600'), ('Posted now', '20', '$2,400'),
                 ('Still unbilled', '10', '$1,200')), (76, 80))
    ]),
    Study('returns', 'Municipal returns', 'SQL', 'offsets/screen.sql',
          'Ontario · 2019–2025 · CAD', 'What does a zero difference hide?', 'offsets/', [
        Example('orillia', 'Orillia', 'Two $7 million entries cancel',
                'Orillia’s 2024 opening figure exceeded the prior closing balance by $7,008,235. An equal adjustment reversed the difference. A check on the net amount alone would miss both entries.',
                (('Orillia · 2024', 'Amount'),
                 ('Opening less prior close', '+$7,008,235'), ('Adjustment', '−$7,008,235'),
                 ('Net difference', '$0')), (20, 25)),
        Example('muskoka', 'Muskoka', 'A line-by-line check can miss the total',
                'In the District of Muskoka’s 2023 return, neither line exceeded $15 million. Together they explain why the year-end comparison and the reported change differ by more than $18 million.',
                (('Muskoka · 2023', 'Amount'),
                 ('Opening less prior close', '−$4,186,322'), ('Adjustment', '−$13,900,964'),
                 ('Net difference', '−$18,087,286')), (27, 34)),
        Example('screen', 'All returns', 'Each test found something the other missed',
                'I compared 2,565 pairs of consecutive returns. I flagged a pair when an individual line or the net difference exceeded the threshold in absolute value. Each flag calls for a review.',
                (('Pairs flagged', '$5m', '$15m'),
                 ('Both tests', '56', '24'), ('Line only', '1', '0'),
                 ('Net only', '0', '1'), ('Either test', '57', '25')), (29, 37))
    ])
]

planning = [
    Study('toronto', 'Program matching', 'Power Query', 'toronto/PowerQuery.txt',
          'Toronto · 2025 · CAD', 'What did three renamed programs change?', 'toronto/#checks', [
        Example('names', 'Names', 'An exact match overstates the variance',
                'Fire Services became Toronto Fire Services. Two other labels changed too. Together the three programs spent $6,407,278 less than forecast. I mapped the names before comparing the reports.',
                (('Program rows', 'Count', 'Over forecast'),
                 ('Exact names', '35', '$164,445,601'), ('After mapping', '38', '$158,038,323'),
                 ('Overstatement', '', '$6,407,278')), (8, 14)),
        Example('join', 'Join checks', 'An unknown name stops the report',
                'I check for 38 distinct program names in each report. A full outer join then keeps every unmatched name in view. One unexpected rename would produce 39 rows and stop the calculation.',
                (('Input or join', 'Rows', 'Decision'), ('All matched', '38', 'Pass'),
                 ('Duplicate key', '38', 'Stop'), ('One new name', '39', 'Stop')), (34, 37)),
        Example('bridge', 'Spending', 'Spending rose faster than the budget',
                'Transportation Services spent $160.6 million more than forecast. The budget rose by only $106.7 million, so unspent funds fell by $53.9 million relative to the September estimate.',
                (('Transportation Services', 'Change'),
                 ('Budget', '+$106,739,542'), ('Unspent funds', '−$53,875,476'),
                 ('Spending', '+$160,615,018')), (41, 45))
    ]),
    Study('variance', 'Budget variances', 'DAX', 'variance/Review.dax.txt',
          'Toronto · Power BI · 2025 · CAD', 'How much did a $2.6 million gap hide?', 'variance/', [
        Example('net', 'Net vs. gross', 'The differences totalled $325.6 million',
                'I separated Transportation Services from the other 37 programs. Spending above forecast in some programs nearly cancelled out the amounts below forecast in others.',
                (('Other 37 programs', 'Amount'),
                 ('Above forecast', '+$161,497,424'), ('Below forecast', '−$164,074,119'),
                 ('Net difference', '−$2,576,695'), ('Absolute differences', '$325,571,543')), (6, 11)),
        Example('rank', 'Five reviews', 'Five programs account for 59.8%',
                'Excluding Transportation Services, 37 programs differed from forecast by $325.6 million in absolute terms. Ranking by the size of the gap covers $13 million more than ranking by budget.',
                (('Rank by', 'Covered', 'Share'),
                 ('Unspent change', '$169.7m', '52.1%'), ('Budget', '$181.7m', '55.8%'),
                 ('Absolute gap', '$194.6m', '59.8%')), (34, 40)),
        Example('control', 'Cross-check', 'Every program balances on its own',
                'For each program I subtract the change in unspent funds from the budget revision and compare that with the spending variance. I add up the absolute errors so a discrepancy in one program can’t cancel out another.',
                (('All 38 programs', 'Change'),
                 ('Budget', '+$266,300,458'), ('Unspent funds', '+$108,262,135'),
                 ('Spending', '+$158,038,323'), ('Unexplained', '$0')), (10, 15))
    ]),
    Study('cash', 'Payment timing', 'Python', 'treasury/verify.py',
          'Fictional invoices · CAD', 'Which invoices should be paid early?', 'treasury/', [
        Example('schedules', 'Cash limit', 'Only 534 schedules keep $50,000 on hand',
                'Each of 12 invoices has two payment dates. I tested all 4,096 combinations with a $40,000 customer payment in week four and checked the lowest weekly balance on each schedule.',
                (('Cash reserve', 'Schedules'),
                 ('Below $50,000', '3,562'), ('At least $50,000', '534'),
                 ('Total tested', '4,096')), (40, 44)),
        Example('discount', 'Discounts', 'Two payment dates are worth $423',
                'I paid Cable early for a $576 discount and gave up the $153 discount on Inspection. The lowest balance still clears the $50,000 reserve.',
                (('Payment plan', 'Low cash', 'Saved'),
                 ('By return', '$55,137', '$2,058'), ('Best feasible', '$54,481', '$2,481'),
                 ('Extra savings', '', '$423')), (47, 55)),
        Example('receipts', 'Late receipt', 'A late payment puts cash below $50,000',
                'Suppose the $40,000 payment arrives in week five instead of week four. Keeping the old schedule takes cash below the reserve. Replanning restores the reserve and costs $171 in discounts.',
                (('Receipt', 'Lowest cash', 'Saved'),
                 ('Week 4', '$54,481', '$2,481'), ('Week 5', '$33,555', '$2,481'),
                 ('Week 5, revised', '$53,966', '$2,310')), (24, 30))
    ])
]


companies = [
    Study('buybacks', 'Cash and buybacks', 'SQL', 'buybacks/periods.sql',
          'SEC filings · Six fiscal years · US dollars', 'What disappears in a six-year total?', 'buybacks/', [
        Example('meta', 'Meta', 'Two shortfalls inside a $70.9 billion surplus',
                'I deducted asset purchases and share buybacks from operating cash flow one year at a time. Meta fell short in two of the six years through 2025. Adding the years first hides those shortfalls.',
                (('Meta · 2020–2025', 'US$ billions'),
                 ('Four surplus years', '+85.241'), ('Two shortfall years', '−14.333'),
                 ('Six years combined', '+70.908')), (18, 21)),
        Example('oracle', 'Oracle', 'Four shortfalls totalled $43.2 billion',
                'Oracle generated more operating cash than it spent on assets and buybacks in two years. Those surpluses offset $17.8 billion of the shortfalls in the other four.',
                (('Oracle · FY 2021–2026', 'US$ billions'),
                 ('Two surplus years', '+17.775'), ('Four shortfall years', '−43.177'),
                 ('Six years combined', '−25.402')), (10, 15)),
        Example('panel', 'Eligibility', 'Six reports can still leave a gap',
                'I required six distinct filings from the same issuer, each year starting the day after the last one ended. Of the 64 companies that qualified, 31 had a positive combined balance and at least one shortfall.',
                (('Selection test', 'Required'),
                 ('Distinct filings', '6'), ('Distinct issuer IDs', '1'),
                 ('Consecutive boundaries', '5'), ('Companies retained', '64')), (25, 30))
    ]),
    Study('sales', 'Sales forecasts', 'SQL', 'forecasts/study.sql',
          'Historical test · Nine companies · US dollars', 'Can past sales improve a forecast?', 'forecasts/', [
        Example('errors', 'Accuracy', 'Closer in 104 of 135 quarters',
                'I adjusted each midpoint using the company’s previous four results. Across the nine companies outside the original NVIDIA study, mean absolute percentage error (MAPE) fell from 2.81% to 1.68%. A win means a closer estimate than the midpoint.',
                (('Forecast', 'MAPE', 'Wins'),
                 ('Midpoint', '2.81%', '—'), ('High end', '2.19%', '98'),
                 ('Adjusted', '1.68%', '104')), (45, 48)),
        Example('history', 'Cutoff', 'The release date determines what counts',
                'On July 29, 2026, Meta reported sales and issued its next forecast. For that forecast I used the four results available that day, including the one just announced.',
                (('Meta · Report date', 'Sales vs. midpoint'),
                 ('Oct 29, 2025', '+4.58%'), ('Jan 28, 2026', '+4.16%'),
                 ('Apr 29, 2026', '+2.38%'), ('Jul 29, 2026', '+2.19%')), (11, 16)),
        Example('median', 'Adjustment', 'A $2.1 billion miss falls to $56 million',
                'I divided actual sales by the forecast midpoint for each of the four preceding quarters. The middle two ratios averaged 1.0327. I multiplied Meta’s next midpoint by the unrounded average.',
                (('Meta · Q3 2026', 'US$ millions'),
                 ('Midpoint', '62,500'), ('Adjusted forecast', '64,545'),
                 ('Reported sales', '64,601')), (19, 24))
    ]),
    Study('freight', 'Freight revenue', 'DAX', 'freight/Freight.dax.txt',
          'CN · Power BI · 2024 vs. 2023 · CAD', 'Why did revenue rise on fewer carloads?', 'freight/', [
        Example('network', 'All freight', 'More ton-miles per carload added $351 million',
                'CN carried fewer carloads and earned less per ton-mile. Heavier loads, longer hauls or both more than offset those declines. I measured each effect in the order shown.',
                (('Freight revenue', 'CAD millions'),
                 ('Carloads', '−137.4'), ('Commodity mix', '+46.1'),
                 ('Ton-miles per carload', '+351.4'), ('Revenue per ton-mile', '−101.1'),
                 ('Change', '+159.0')), (70, 75)),
        Example('intermodal', 'Intermodal', 'More traffic, $66 million less revenue',
                'Intermodal traffic rose from 47.9 to 50.2 billion revenue ton-miles. At the prior year’s rate it would have generated $184 million more than in 2023. The lower rate more than erased that gain.',
                (('Intermodal revenue', 'CAD millions'),
                 ('2023', '3,823'), ('2024 at 2023 rate', '4,007'),
                 ('2024 actual', '3,757'), ('Change from 2023', '−66')), (60, 66)),
        Example('total', 'Roll-up', 'Round after adding the seven groups',
                'I calculate each effect separately by commodity and add the unrounded amounts. The four effects together must explain the change in freight revenue. Other revenue stays outside the comparison.',
                (('All freight', 'CAD millions'),
                 ('2023', '16,236'), ('2024', '16,395'), ('Four effects combined', '+159'),
                 ('Unexplained', '0')), (78, 87))
    ])
]

groups = [('Accounting controls', controls), ('Planning and analysis', planning), ('Company reports', companies)]
