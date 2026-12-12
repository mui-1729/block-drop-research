# 2026-12-13 progress: internal compression and integer resource bounds

## New analytic results
- [Internal gap compression and integer-context evaluator](../proofs/low-strip-internal-gap-and-integer-context.md): every internal 1-run of length g>=2 may be lengthened by 3 at exact game-value cost -1, with arbitrary adjacent low-height words. Canonical compression to an integer Q and a core of at most 3b positive columns, where b counts nonisolated height-2 columns. Four threshold recurrences evaluate every integer shift and optional star without expanding the integer reserve. A concrete counterexample shows that the four thresholds of individual components are not a congruence for arbitrary low-height sums.
- [Right-bank strategy and longest Right-only play](../proofs/low-strip-right-bank-and-longest-play.md): constructive lower bounds on the required Left integer reserve from disjoint 111 and 222 triples. Exact maximum Right-only move count via disjoint square selection and two independent triple packings, computed by a nine-state linear scan. This yields a game-value lower bound and a sufficient Left-win threshold.

## Verification actually run
- [Internal compression log](../results/low-strip-internal-gap-2026-12-13.txt): 28,891 reported conditions, including two deliberate counterexamples.
- [Resource bounds log](../results/low-strip-resource-bounds-2026-12-13.txt): 17,845 board/length conditions.
Total 46,736 heterogeneous conditions; the counts may overlap and do not represent unique positions.

## Scope and remaining goals
All new results concern the zero-clear, low-height family (with independent integer resources and specified impartial contexts). Integer-context evaluation of the compressed core still uses finite successor recursion; the new resource bounds do not decide every intermediate threshold. The arbitrary-height connected game, mixed-context complete composition, and positive remaining clears are not solved. Existing parallel main work is preserved; no merge or external proof review was performed.
