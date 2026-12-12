# 2026-12-12 research summary: universal low strips and resource grids

## Completed in this continuation

1. [Universal six-element outcome monoid](../proofs/low-strip-universal-six-monoid.md): arbitrary finite width and arbitrary low-height independent components, with minimality. No restrictions on the number or length of 2-runs.
2. [Neutral words and linear nonrecursive evaluation](../proofs/low-strip-neutral-words-linear-evaluation.md): exact classification of 0/* connected words, maximum neutral length 8, sharp absorbing cutoff 19, O(w) evaluation and O(w) enumeration of all winning moves.
3. [Concentrated escape and grid ladders](../proofs/square-free-concentrated-escape-and-grid-ladders.md): exact game values and option dominance for square-free positive intervals of arbitrary width when all vertical resources lie in one triple of a maximum horizontal packing. Allows both divisible and nondivisible high columns, including two escape columns.
4. [Fixed-right monotone multidimensional grids](../proofs/fixed-right-monotone-multigrid-two-option-theorem.md): abstract CGT compression theorem for arbitrary number of resource counters with strictly increasing numeric boundary values above a fixed right response. At most two maximal left options, exact values, and counterexample when strict increase is removed.

[Completed verification log](../results/low-strip-universal-and-grid-verification-2026-12-12.txt): 48,321 heterogeneous test conditions with overlap, all reported completed runs successful.

## What is NOT solved

The six labels are complete only in the low-height independent context. They are not full Conway canonical forms. In particular, G(111)=−1 and G(111111)=−2 both have label A. Adding a height-3 isolated column gives +1 and distinguishes P from R. This is an immediate obstacle to simply combining the low-height six labels with the existing positive width-two five labels. The main theorem on infinite numerical context classes is consistent with this example.

A useful next target is an arithmetic description of mixed low-height components and positive integer/dyadic or ladder components, preserving cancellation and comparison against numeric shifts. Then study connected regions with multiple vertical resource concentrations (not one maximum H triple), and arbitrary higher columns with legal S. The fixed-right multigrid theorem applies only after proving the fixed right response and strict monotone numerical exits; it cannot be applied to arbitrary positive-clear states by analogy alone.

The original two-phase goal for 4×4/5×5 with positive remaining clears, and arbitrary n×n complete evaluation, remain open. The low-height theorem can be used as an exact r=0 terminal subroutine. These additions are on a separate research branch; no main merge or third-party audit has been performed. Prior exact short-run results are preserved and independently rerun for the reported ranges.
