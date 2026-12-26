# Which invoices would you pay early?

Jayson M.S. Horan · Treasury puzzle · December 2026

Open [index.html](index.html) in a browser. It runs offline with no installation, account or server. All figures are synthetic Canadian dollars. The page is self-contained and can be shared on its own.

## Try a round

1. Start with $110,000 and keep $50,000 in reserve. A customer pays $40,000 in week 4.
2. The opening plan takes the best discounts by return, subject to the cash reserve. It saves $2,058. Try a swap to improve it, or clear the plan and start from scratch. Each choice earns a discount and changes the cash balance in one or more weeks. Opening cash and every week-end balance must meet the reserve. The goal is to maximize the discounts.
3. Choose **Check my schedule** to compare with every possible combination. Reverse an individual invoice in the model to find out which decisions matter most.
4. Choose **Delay the cheque by one week**. The best set of invoices from the previous round stays selected. Find a way to meet the same reserve with the later receipt.

**Load return ranking** uses the discount earned per dollar paid per week advanced. It tests the full cash schedule each time it adds a discount. A rank alone cannot tell you which combinations are best.

## What a late payment costs

After checking your plan, compare all four receipt dates. With the default opening cash and reserve, the best plan for a week 4 payment saves $2,481. If you pay the same invoices and the receipt slips to week 5, cash falls $16,445 short of the reserve. Replanning for week 5 saves $2,310.

If the customer could pay in any of weeks 4 to 7 and you must choose once, plan for week 7. Moving the payment earlier can only raise interim balances or leave them unchanged. The best week 7 plan saves $1,713, giving up $768 relative to a guaranteed week 4 receipt. The page lets you load this plan and check it under each date.

## What the numbers mean

The amounts under your choices show the opening and nine closing balances for your own plan. The model’s payment run, cash book and optional CSV download show its best feasible plan. If none is feasible, the model reports the minimum extra opening cash required. No invoice can be split or paid late. All receipts clear before the week's payments. This exercise omits financing, taxes and interest.

## Reproduce the answer

Run `python verify.py` from the extracted folder with Python 3.10 or later. The verifier independently enumerates all 4,096 schedules for each of the four receipt dates. It checks inputs against the HTML, reconciles closing cash to discounts and tests the shortage example. No packages or network access are required.


