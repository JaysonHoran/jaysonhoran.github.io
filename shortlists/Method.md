# Comparing two shortlists with missing decisions

**Jayson M.S. Horan** · December 2026 · [Worked example online](https://jaysonhoran.github.io/shortlists/)

## The decision

On one frozen batch, would changing the ranking rule find more duplicate cases at the same capacity? Would those cases add up to more money? Each case has a known gross amount in cents and one fixed binary finding. Decide which question matters before judging the rule.

In the example, 35 of the 50 cases are common to both lists. Checking them takes 35 slots if operations requires their review. Use the remaining 15 slots to study the 30 exclusive cases. This pilot changes which cases receive attention. Any mandatory checks take precedence. If even one skipped case is unacceptable, run a retrospective comparison on adjudicated decisions or fund the extra reviews separately.

The analysis measures this batch alone. It does not estimate the absolute share of duplicates, payments missed by both rules, actual recoveries, future performance or the best possible ranking. The comparison requires the same unit, cutoff, currency, decision standard and reporting date on both sides. Collapse related flags before ranking. A single payment appearing in multiple candidate pairs can otherwise contribute more than once.

## 1. Sharp limits without a sampling assumption

Let A denote cases unique to the current list and B cases unique to the proposed list. Both contain h cases. Shared and omitted cases contribute zero to both differences. For case i, let zᵢ be one for a duplicate and zero for a clear case. Let cᵢ be the positive amount in cents. The exact differences are

    Δcount = sum(B, zᵢ)    − sum(A, zᵢ)
    Δvalue = sum(B, cᵢzᵢ) − sum(A, cᵢzᵢ).

Compute the contribution already known. The lower endpoints subtract the count and value of every unresolved A case. The upper endpoints add those of every unresolved B case. Both extremes are attainable when there are no further restrictions on the labels. Shared cases can remain unresolved without changing the comparison. No missing-at-random condition is needed.

## 2. A single score for both outcomes

Set N = 2h. In a fixed order of these N cases, give the proposed rule one point for a duplicate on B or a clear payment on A. Write yᵢ = zᵢ on B and yᵢ = 1 − zᵢ on A. Let K be the sum of all N points. Then

    Δcount = K − h
    Δvalue = sum(i, cᵢyᵢ) − sum(A, cᵢ).

Only the second expression involves weights. A confidence interval for K alone would lose information about which specific amounts are still possible. Instead retain entire feasible paths of the binary score. Projecting them gives the count range and the most extreme amounts permitted at each count.

## 3. Exact calibration over a single random order

Freeze cases, weights, both rankings, capacity and the definition of a duplicate. Randomly permute all N disagreements once, uniformly and independently of the fixed data. Save this order before review. The app uses Fisher–Yates with uniform 32-bit draws, rejecting the incomplete last bucket. The actual order is part of the data. Never sort it by completion time or silently regenerate it.

For any hypothesized total K, all C(N,K) binary strings with K ones are equally likely under that design if K is true. Every such string corresponds to K!(N−K)! permutations of the cases. The probability of s points by step t is

    p(t,s,K) = C(t,s) C(N−t,K−s) / C(N,K).

Here C denotes a binomial coefficient. I use the score

    w(t,s,K) = (t+1) C(t,s) C(N−t,K−s).

Smaller scores are more surprising. After division by C(N,K), this is the prefix-count probability divided by the uniform mixture probability 1/(t+1). This ordering is motivated by the prior-to-posterior confidence sequence of Waudby-Smith and Ramdas, Theorem 2.1, with a uniform prior on K. Their sequential approach supplies the starting point. The calculation below calibrates the minimum directly by counting full paths and needs no asymptotic approximation.

For each K separately, take the **largest** threshold q among possible cell scores for which at least 95% of full strings satisfy

    w(t,sₜ,K) ≥ q     for every t from 0 through N.

The threshold depends only on N and K. It cannot be chosen using the observed decisions. Ties at q are accepted together. The exact recurrence starts with D(0,0) = 1 when the initial cell passes, and zero otherwise. A forbidden or infeasible cell gets zero. For every permitted cell use

    D(t,s) = D(t−1,s) + D(t−1,s−1).

There are D(N,K) surviving strings. A threshold passes when 20 D(N,K) ≥ 19 C(N,K). The number surviving decreases weakly as q rises, so a binary search of the sorted distinct scores finds the cutoff. The implementation uses exact integer arithmetic for the scores, paths and comparison. It does not tune the score after seeing a draw. Maximality applies only to this score and this common threshold over times for each K.

## 4. Unanswered cases and unequal dollar amounts

Repeat the recurrence over the allowed cells for each K. At position i the next bit must equal the observed point if resolved. If unresolved, retain both choices. Store the least and greatest accumulated weighted sums attainable at each cell.

    A zero step comes from (t−1,s) and adds 0.
    A one step comes from (t−1,s−1) and adds cₜ.

Take a minimum and maximum over reachable predecessors. This is exact by induction. The future restrictions depend only on the current cell and the fixed sequence of known and unknown positions, so discarding interior weighted sums cannot change an extremum. The JavaScript array is updated in descending order of s. At t = N take the endpoints at K and subtract the total amount of A. Repeat for all K. Integer cents stay below the exact-integer limit for JavaScript numbers under the input limits.

The summary gives the outer endpoints and a table of the amount extremes at each retained count difference. Intermediate amounts may be impossible. A count endpoint and a value endpoint can come from different completions. The test can reject every completion, including on a rare draw under correct use. In that case report only the logical ranges and check the inputs. A redraw would invalidate the design.

## 5. Why delayed decisions are covered

Fix the full population of cases and its actual findings. The only randomness is the original permutation. By calibration, with probability at least 0.95 the **true full path** passes every step for its true K. On that one event, revealing any subset of true labels leaves this path feasible. This holds simultaneously for every subset, including subsets chosen adaptively or returned out of order. Therefore both projected ranges contain their true values throughout review on the same event. Taking the full logical bounds when no completion passes cannot reduce coverage.

This is an unconditional guarantee over the initial random order. It is not a probability attached to the particular answer after observing a chosen order. It does not cover incorrect adjudication, a ranking updated in response to findings, choosing a different cutoff after review, redrawing or selectively reporting one of many comparisons. The file format validates structure but cannot certify a reviewer's conduct. Use the logical bounds whenever the design cannot be verified.

## 6. Worked case and checks

With 15 exclusive replies, all possible completions give **−3 to +12 duplicates** and **−$14,755 to −$2,365** relative to the current list. At 29 answers with just P040 missing, count is +7 or +8. The value change is exactly −$8,670 or +$1,030. On full review, the 15 new cases contain ten duplicates worth $5,340 and the 15 replaced cases contain three worth $14,010. The net is +7 and −$8,670. Shared cases cancel. The example order was deliberately chosen and carries no sampling claim.

Running **python verify.py** with Node.js installed checks the following.

- For every even N through 120 and every K, an independent backwards recursion counts paths and checks each JavaScript boundary cell. The selected threshold keeps at least 95%. Raising it by one fails. The smallest coverage is exactly 19/20, including N = 20 and K = 1.
- In 3,579 of the 3,721 size and count pairs this calibration retains strictly fewer paths than the uncalibrated rule (t+1)p > 1/20. The remaining pairs tie. A change in path count need not change either endpoint for particular observed data.
- For every even N through 10 on a fixed unequal-weight test fixture, Python sorts the minima of all binary paths directly. It then enumerates all 66,430 partial states and 1,118,481 compatible completions. Logical bounds, calibrated bounds and the amount extrema at every feasible count match the JavaScript results.
- Additional tests cover identical lists, rejected paths, a delayed decision, inconsistent inputs, saved reviews, the maximum amount, all 24 orders of a four-item shuffle and conflicting CSV decisions.

## Reference

Ian Waudby-Smith and Aaditya Ramdas (2020). [Confidence sequences for sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html). Advances in Neural Information Processing Systems 33. [Full paper](https://arxiv.org/abs/2006.04347).
