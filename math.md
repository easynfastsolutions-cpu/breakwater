# What can the totals alone tell us?

All weights are nonnegative integer cents. Assume at least one row and one column. Let X be the exchange-by-counterasset reserve matrix, with total T, row sums r and column sums c. A failure removes every pool in row i or column j. By inclusion and exclusion the remaining amount is T − rᵢ − cⱼ + Xᵢⱼ. Define S as the minimum remaining amount over all pairs, including empty intersections.

## What the three methods compute

- Independent choice restricts both groups to a maximum row and maximum column, using the most damaging tie. It subtracts overlap correctly but can choose the wrong pair.
- Best greedy order restricts at least one group to a maximum. This tries an exchange first and also a paired asset first, optimizing the second choice after eliminating the first.
- Exact search allows all pairs. After forming the matrix, it costs O(number of pools + rows × columns). The audit checks every candidate against physically filtering the pool records.

The methods search nested sets, so exact remaining ≤ greedy remaining ≤ independent remaining. For the synthetic matrix [[3,4,0],[4,0,2],[0,2,0]], the row and column totals are both (7,6,2). Greedy leaves 4 but the second row and second column leave 3. That example prevents a universal conclusion from a tie on real data.

## Sharp endpoints with fixed totals

**Proposition.** Sort r and c in descending order. Allow all nonnegative matrices with exactly those row and column totals, including allocations to previously empty cells. Define

    B(r,c) = max over k = 1,…,length(c) of
             ceil(((k−1)r₁ + c₁ + … + cₖ) / k).

Then the smallest possible S is max(0,T−r₁−c₁), and the largest possible S is T − max(B(r,c), B(c,r)). Both are attained. These endpoints bound the information missing from the two sets of totals. They permit hypothetical pairings that may never exist on-chain.

**Lower endpoint.** A union can remove at most T and at most r₁+c₁. Set X₁₁ to max(0,r₁+c₁−T), the Fréchet lower bound. Fill the rest of the first row from the remaining columns. Their total capacity is sufficient. Then fill all other rows from the remaining column capacities. The first union reaches its upper limit, proving equality.

**Upper endpoint.** Target a maximum removable amount M, so each cell must hold at least Lᵢⱼ=max(0,rᵢ+cⱼ−M). These floors fit precisely when every row and column can pay for its floors. Sufficiency follows by subtracting the floors and greedily filling the remaining nonnegative margins. Their grand totals agree, so this procedure terminates, using only integer cents.

For a given row, the sum of positive parts is the largest subset sum, with the empty set allowed. For subsets of size k the first k sorted columns maximize it. Thus the row condition is equivalent to kM ≥ (k−1)rᵢ + c₁+…+cₖ for every k≥1. The largest row dominates each inequality. Repeating with columns gives the claimed minimum M. Sorting plus prefix sums yields the closed form. The browser independently binary-searches feasible floors and constructs both witness matrices, checking all totals and the attained objective.

## Missing-reserve bound

Add pools with total weight U, leaving every observed weight and classification unchanged. The new minimum lies between S and S+U. A new pair cannot remove more observed mass than the original maximizing pair, and the original pair remains available. Divide by T+U to obtain the displayed interval. This is a conditional bound, with no estimate of U. The top-ten sensitivity is also a nested-data check using the other observed pools as the added mass.

## Falsification record

- audit.py checks all 19,683 three-by-three arrays over {0,1,2} against direct deletion and verifies nested bounds. It repeats direct deletion on the snapshot and two sensitivity specifications.
- margins.py checks all 48,620 nonnegative three-by-three integer tables with total at most nine. For each of 7,942 distinct ordered margin pairs, it compares the exact formula to the minimum and maximum by exhaustive enumeration.
- ui_test.py cross-checks browser and Python answers on 72 token and mode combinations. It constructs low, observed and high maps and exercises selection, search, download and mobile layout.
- The original questions and test thresholds are in protocol.md. The fixed-margin theorem, hidden-mass slider and constructive maps were added after inspecting initial results. They are exploratory additions.
