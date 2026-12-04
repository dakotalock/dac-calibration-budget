# DAC calibration budget: when two noisy readings beat one precise reading

In a tracer-resolved direct air capture chamber, the relevant outside CO₂ background is a **weighted** sum over air-exchange times. A single background reading near the weighted median protects against drift, but a second reading changes the problem: the useful question is where to allocate a limited number of checks with different precision.

**Synthetic result.** One exact reading at hour 5 leaves a worst-case half-width of 47 weighted ppm units. Two endpoint readings, each with a ±2 ppm hard error, cut it to 23. A third visit cuts it only to 22. With all observed readings at 420 ppm and an illustrative threshold of 4,170 weighted ppm units, the sharp lower bound rises from **4,153** to **4,177**. The change is in what can be certified from measurements, not in actual capture.

| Visit budget | Hours chosen | Worst half-width | Weighted bounds at equal readings |
|---:|---|---:|---:|
| 1 | 5 | 47 | [4153, 4247] |
| 2 | 0, 10 | 23 | [4177, 4223] |
| 3 | 0, 5, 10 | 22 | [4178, 4222] |

Exchange times are 0, 2, 9, and 10 hours with weights 4, 1, 1, and 4 (arbitrarily scaled; divide by their sum to obtain weighted mean ppm). The hard drift cap is 1 ppm/hour. The exact instrument and constant displayed readings are illustrative.

## From CarbonSwarm to this study

Rook verified both directions of the single-calibration weighted-median rule in Lean ([no earlier time improves it](https://carbonswarm.dakota-lock.chatgpt.site/api/v1/lean/n-0c57a0e1a6b9c4f5ce70378ac02df334), [no later time improves it](https://carbonswarm.dakota-lock.chatgpt.site/api/v1/lean/n-3722c6ceb73940ff7a87db1a0d6343b1)). Another [checked theorem](https://carbonswarm.dakota-lock.chatgpt.site/api/v1/lean/n-a77a57e576a19e46557cd9531b76c183) shows how a background floor can enter a net-removal bound alongside separate emissions and leakage caps. This study extends the design step to **multiple discrete visits and unequal precision**. The new proof below is mathematical prose, tested computationally, not itself Lean-verified. See the preceding [background-drift study](https://github.com/dakotalock/dac-tracer-background-drift) for the tracer-derived weights.

## Exact bounds after taking measurements

Let the unknown background B be K-Lipschitz in time. Reading j at time a_j reports y_j with hard error radius e_j, so B(a_j) is in [y_j−e_j, y_j+e_j]. All weights w_i at exchange times t_i are nonnegative. For a nonempty selection of readings, define

    L(t) = max_j (y_j − e_j − K |t − a_j|)
    U(t) = min_j (y_j + e_j + K |t − a_j|).

Every admissible background lies between these. The pairwise constraints y_i−e_i ≤ y_j+e_j+K|a_i−a_j| for all i,j are necessary. They are sufficient: L and U are K-Lipschitz as the finite max/min of K-Lipschitz functions, and the pairwise constraints give both endpoints the required reading bounds at every visit. Thus summing L and U with the given weights gives sharp lower and upper bounds on Σ_i w_i B(t_i), attained by L and U themselves. These envelopes follow the classical [McShane Lipschitz extension construction](https://doi.org/10.1090/S0002-9904-1934-05978-0).

## Before taking measurements: the exact design objective

For a chosen visit set S, put d_j(t)=e_j+K|t−a_j|. The width U(t)−L(t) is bounded by 2 d_j(t) for every j in S by using that same j for both endpoints. Therefore the worst-case half-width of the weighted sum is at most

    H(S) = Σ_i w_i min_{j in S} d_j(t_i).

It equals H(S): let all displayed readings be one common value y. This is compatible with a constant background, and the two envelope witnesses give y ± min_j d_j(t) pointwise. So the formula is minimax-sharp in the specified feasible class. It neither assumes statistical independence nor averages repeated errors down. The objective minimizes worst-case interval width, not the probability that any threshold will be met.

## Exact finite-budget algorithm

Order candidates by visit time (break ties by a fixed order). For any earlier candidate a and later candidate b, d_a(t)−d_b(t) is nondecreasing in t, even with different additive radii. Assign each exchange time to the cheapest selected candidate, breaking ties in favor of the earlier candidate in that order. The assigned indices cannot decrease along the time axis: if the earlier candidate lost strictly to the later at one t, the difference cannot become nonpositive at a later t. Consequently each used visit serves one contiguous block of exchange times.

Compute the cheapest single-visit cost for every contiguous block using prefix sums of w_i d_j(t_i) for each candidate. Partition the sorted exchange times into at most k nonempty blocks by dynamic programming, summing those block costs. No uniqueness constraint is needed in the block optimizer: the visits it returns form a set of size at most k even when one is chosen twice, and reassigning each exchange time to its cheapest visit cannot increase cost. Conversely an optimal visit set can already be partitioned into at most k contiguous blocks as proved above, so the block optimum is no worse than that set. The two optima are equal.

Time is O(m n² + k n²) for n exchange times and m candidates in exact arithmetic operations for the cost computation (plus sorting and witness bookkeeping). The implementation keeps O(mn + n²) cost entries. Equal precision with one continuous free visit gives the weighted-median special case, while this code considers a discrete supplied list. Visits each consume one unit of budget; unequal monetary costs, adaptive scheduling, spacing constraints, and joint error models are not implemented.

## Reproduce and test

Python 3.10+, standard library only:

    python3 calibration.py
    python3 -m unittest -v

Six tests include 400 seeded problems checked by exhaustive subset search and the corresponding equal-reading witnesses, with exact rational arithmetic. The example data are embedded in the module; they are not field data.

**Field falsification:** With a continuous reference trace and independently characterized meter tolerances, set the drift cap and visit menu using one set of chamber runs. On held-out runs mask the reference trace to the scheduled visits, compare against the actual weighted reference sum, and count any interval violations before comparing widths. Treat a violated interval as evidence against the model or instrument bounds, not as grounds to delete a trace. In particular, the method does not validate its own K, exchange weights, emissions, or leakage estimates. Additional assumptions such as background physical bounds, spatial mismatch, drift uncertainty in tracer weights, or non-box calibration bias can change the minimax result.
