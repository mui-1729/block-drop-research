# 全研究ファイル索引

定理の結論と現在の証明水準は [THEOREMS.md](THEOREMS.md) を優先する。以下は整理時点のファイルを役割別に分類した索引。旧証明・旧候補も含むため、掲載自体は正しさの認定を意味しない。既存パスを維持してリンク切れを避ける。

## 主要文書

- [README.md](README.md)
- [RULES.md](RULES.md)
- [THEOREMS.md](THEOREMS.md)
- [THEORY.md](THEORY.md)
- [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md)
- [INDEX.md](INDEX.md)
- [REFERENCES.md](REFERENCES.md)
- [PROVENANCE.md](PROVENANCE.md)

## $O(1)$ 評価器（`evaluation/`）

- [five-all-boards-win.py](evaluation/five-all-boards-win.py) — 非不偏 5×5 全到達可能盤面（2,029 鏡映 / 3,993 生）・全 $r \ge 0$ の勝敗・必勝手 $O(1)$ 評価器
- [four-all-boards.js](evaluation/four-all-boards.js) — 非不偏 4×4 全 231 到達可能盤面種・任意 $r \ge 0$ の厳密 Conway 標準形・birthday $O(1)$ 評価器
- [four-empty-all.js](evaluation/four-empty-all.js) — 非不偏 4×4 空盤面・全 $r \ge 0$ の正規化残差評価・任意シフト対 $O(1)$ 比較器
- [four-empty-high.js](evaluation/four-empty-high.js) — 非不偏 4×4 空盤面・高残数 $r \ge 24$ の基底 DAG 厳密標準形評価器
- [impartial-square-sg.py](evaluation/impartial-square-sg.py) — 不偏 3×3・4×4・5×5 全 $r \ge 0$ の厳密 SG 値・通常選言和 Nim-XOR 勝敗 $O(1)$ 評価器

## 正方形・全消去上限

- [impartial-square-sg-values-345.md](proofs/impartial-square-sg-values-345.md)・[SG検算](verification/verify_impartial_square_sg_345.py)・[ログ](results/impartial-square-sg-345.txt)・[SG参照表](results/impartial-square-sg-345.json)・[O(1)評価器](evaluation/impartial-square-sg.py)
- [impartial-five-by-five-period-930.md](proofs/impartial-five-by-five-period-930.md)
- [seven-all-clears-direct-strategy.md](proofs/seven-all-clears-direct-strategy.md)
- [seven-square-all-budgets.md](proofs/seven-square-all-budgets.md)
- [square-board-3x3-4x4.md](proofs/square-board-3x3-4x4.md)
- [square-five-all-clears-direct-strategy.md](proofs/square-five-all-clears-direct-strategy.md)
- [square-five-one-clear-partizan.md](proofs/square-five-one-clear-partizan.md)
- [square-five-two-to-four-clears-partizan.md](proofs/square-five-two-to-four-clears-partizan.md)
- [square-four-all-clears-direct-strategy.md](proofs/square-four-all-clears-direct-strategy.md)
- [square-four-complete-classification-certificate.md](proofs/square-four-complete-classification-certificate.md)
- [square-four-full-r-classification.md](proofs/square-four-full-r-classification.md)
- [square-four-one-clear.md](proofs/square-four-one-clear.md)
- [square-four-positive-budget-structure.md](proofs/square-four-positive-budget-structure.md)
- [square-four-r3-y2-auxiliary.md](proofs/square-four-r3-y2-auxiliary.md)
- [square-four-three-clears-partizan.md](proofs/square-four-three-clears-partizan.md)
- [square-four-two-clears-impartial.md](proofs/square-four-two-clears-impartial.md)
- [square-four-two-clears-partizan.md](proofs/square-four-two-clears-partizan.md)
- [square-six-all-clears-direct-strategy.md](proofs/square-six-all-clears-direct-strategy.md)
- [square-six-all-clears-local-compression-table.md](proofs/square-six-all-clears-local-compression-table.md)
- [square-six-analytic-clear-forcing.md](proofs/square-six-analytic-clear-forcing.md)
- [square-six-local-right-second-classification.md](proofs/square-six-local-right-second-classification.md)
- [square-six-no-clear-constructive.md](proofs/square-six-no-clear-constructive.md)
- [square-six-nonimpartial-classification.md](proofs/square-six-nonimpartial-classification.md)
- [square-six-one-clear-constructive.md](proofs/square-six-one-clear-constructive.md)
- [square-six-positive-clear-geometric-reduction.md](proofs/square-six-positive-clear-geometric-reduction.md)

## 共通構造・周期・長方形

- [非不偏 5×5 空盤面および不変族 $\mathcal{F}^* = B_{\mathrm{clean}} \cup \mathcal{E}_2$ の完全無表・純解析証明（水準 A）](proofs/shared-clear-five-empty-pure-level-a.md)・[完全無表純解析検算](verification/verify_five_empty_pure_level_a.py)・[実行ログ](results/five-empty-pure-level-a.txt)

- [非不偏 5×5 の純解析 $r \ge 6$ 帰納化と 9 盤面 $\mathbb{Z}_2^2$ 核による空盤面自給証明](proofs/shared-clear-five-empty-level-a.md)・[空盤面自給・$r \ge 6$ 純解析検算](verification/verify_five_empty_level_a.py)・[実行ログ](results/five-empty-level-a.txt)

- [非不偏 5×5 の純解析閉形式公式と構造的障壁定理](proofs/shared-clear-five-analytic-formulas.md)・[純解析公式検算](verification/verify_five_analytic_formulas.py)・[実行ログ](results/five-analytic-formulas.txt)

- [非不偏 5×5 低残数域 $r=1 \sim 5$ の完全構造理論](proofs/shared-clear-five-low-budget-one-to-five-structure.md)・[低残数構造検算](verification/verify_five_low_budget_one_to_five.py)・[実行ログ](results/five-low-budget-one-to-five.txt)

- [非不偏 5×5 全盤面の完全必勝理論](proofs/shared-clear-five-all-boards-winning-theory.md)・[独立二重エンジン検算](verification/verify_five_all_boards_winning.py)・[実行ログ](results/five-all-boards-winning.txt)・[全盤面表JSON](results/five-all-boards-winning-table.json)・[$O(1)$全盤面評価器](evaluation/five-all-boards-win.py)

- [4×4全231盤面種の補助頂点ゼロ周期6標準形再帰・厳密birthday法則](proofs/shared-clear-four-all-boards-canonical-recursion.md)・[全231種証明書検算](verification/verify_four_all_boards_canonical.js)・[実行ログ](results/four-all-boards-canonical.txt)・[テンプレートJSON](results/four-all-boards-canonical-template.json)・[全盤面評価器](evaluation/four-all-boards.js)

- [4×4空盤面の正規化残差の完全順序・全シフト対比較](proofs/shared-clear-four-normalized-residual-order.md)・[順序・間隙証明書検算](verification/verify_four_normalized_residual_order.js)・[実行ログ](results/four-normalized-residual-order.txt)・[全残数DAG](results/four-exact-root-low-dag.json)・[全残数評価・比較器](evaluation/four-empty-all.js)

- [4×4空盤面の厳密再帰式・標準形birthday](proofs/shared-clear-four-exact-root-recursion.md)・[比較証明書](verification/verify_four_pair_order_affine_band.js)・[最終再帰証明書](verification/verify_four_exact_root_recursion.js)・[実行ログ](results/four-exact-root-recursion.txt)・[基底監査](verification/verify_four_exact_root_base_and_birthday.js)・[基底DAG](results/four-exact-root-base-dag.json)・[評価器](evaluation/four-empty-high.js)

- [4×4の右可逆手と片側標準形](proofs/shared-clear-four-right-zero-reduction.md)・[残数差証明書](verification/verify_four_right_zero_conditional.js)・[標準形監査](verification/verify_four_right_zero_forms.js)・[証明書ログ](results/four-right-zero-conditional.txt)・[標準形ログ](results/four-right-zero-forms.txt)

- [高残数正方形の厳密対比較・正規化残差](proofs/shared-clear-square-up-pair-comparison.md)・[順序検算](verification/verify_square_four_up_shift_comparisons.js)・[対閾値検算](verification/verify_pair_up_threshold_product.js)・[高残数係数検算](verification/verify_square_high_budget_pair_enclosure.js)
- [符号付き多成分和の単点XOR包囲](proofs/shared-clear-square-signed-multisum.md)・[検算](verification/verify_singleton_xor_enclosure.js)・[ログ](results/singleton-xor-enclosure.txt)

- [鋭い二点up境界](proofs/birthday-up-frontier.md)・[検算](verification/verify_birthday_up_frontier.js)・[ログ](results/birthday-up-frontier.txt)
- [4〜6正方形の生形式birthday](proofs/square-raw-birthday-456.md)・[検算](verification/verify_square_raw_birthday_456.js)・[ログ](results/square-raw-birthday-456.txt)
- [7正方形の生形式birthday](proofs/seven-raw-birthday.md)・[検算](verification/verify_seven_raw_birthday.js)・[ログ](results/seven-raw-birthday.txt)
- [最大平均消去サイクルと最終アフィン周期](proofs/raw-birthday-maxplus.md)・[検算](verification/verify_raw_birthday_maxplus.js)・[ログ](results/raw-birthday-maxplus.txt)

- [低占有量障壁と反復強制](proofs/shared-clear-five-reset-mass-obstruction.md)・[検算](verification/verify_five_reset_mass_obstruction.js)・[ログ](results/five-reset-mass-obstruction.txt)
- [六種位相マスクと周期4](proofs/shared-clear-five-reset-phase-algebra.md)・[検算](verification/verify_five_reset_phase_algebra.js)・[ログ](results/five-reset-phase-algebra.txt)
- [全有限周期の応手障壁](proofs/shared-clear-five-reset-periodic-policy-obstruction.md)・[検算](verification/verify_five_reset_periodic_policy_obstruction.js)・[ログ](results/five-reset-periodic-policy-obstruction.txt)
- [最小の正確残数観測帯](proofs/shared-clear-five-reset-minimal-exact-band.md)・[検算](verification/verify_five_reset_minimal_exact_band.js)・[ログ](results/five-reset-minimal-exact-band.txt)

- [低コンパクト維持戦略の最小切替残数](proofs/shared-clear-five-low-reset-cutoff.md)・[ログ](results/five-low-reset-cutoff.txt)
- [任意手番での終盤切替](proofs/shared-clear-five-flexible-reset-cutoff.md)・[ログ](results/five-flexible-reset-cutoff.txt)
- [消費3イベントの出口圧縮](proofs/shared-clear-five-three-event-boundary.md)・[検算](verification/verify_five_three_event_boundary.js)・[ログ](results/five-three-event-boundary.txt)

- [幅5低コンパクトの総占有数降下と有界帰還](proofs/shared-clear-five-low-mass-descent.md)
- [検算](verification/verify_five_low_mass_descent.js)・[ログ](results/five-low-mass-descent.txt)

- [5×5コンパクト起点の無消去長4](proofs/shared-clear-five-compact-epoch-four.md)
- [幅5・高さ3列の降下ランク](proofs/shared-clear-five-high-column-descent.md)
- [5×5エポック検算](verification/verify_five_compact_epoch_four.js)・[ログ](results/five-compact-epoch-four.txt)
- [高さ3降下検算](verification/verify_five_high_column_descent.js)・[ログ](results/five-high-column-descent.txt)

- [実到達5×5の全残数着手優越](proofs/shared-clear-reachable-five-dominance.md)
- [合法着地高・支持長による厳密局面商](proofs/shared-clear-landing-envelope-quotient.md)
- [着地署名検算](verification/verify_shared_clear_landing_signature.js)・[連結検算](verification/verify_shared_clear_landing_concatenation.js)・[検算ログ](results/shared-clear-landing-envelope.txt)

- [占有数7打切り合同](proofs/shared-clear-saturated-count-congruence.md)
- [一般消去出口のラベル付きゲーム積](proofs/shared-clear-labelled-exit-product.md)
- [任意n>=7の正方形における着手除去族](proofs/shared-clear-square-local-dominance-family.md)
- [占有数打切り検算](verification/verify_shared_clear_saturated_counts.js)・[出口積検算](verification/verify_shared_clear_exit_product.js)・[正方形優越検算](verification/verify_shared_clear_square_local_dominance.js)・[実行ログ](results/shared-clear-exit-research-xix-xxi.txt)

- [吸収境界ゲームの幅ランク](proofs/shared-clear-absorbing-width-rank.md)
- [初回消去の相互作用グラフと通常和](proofs/shared-clear-interaction-graph-absorption-sum.md)
- [弱支持列ランクとH不能区間](proofs/shared-clear-weak-support-rank.md)
- [高さ14以上の幅2全コンパクト型の整数比較](proofs/shared-clear-width-two-tall-infinitesimals.md)
- [吸収ランク検算](verification/verify_absorbing_clear_rank.js)・[相互作用グラフ検算](verification/verify_absorbing_component_sum.js)・[弱支持ランク検算](verification/verify_first_event_weak_support.js)・[高さ14以上の幅2検算](verification/verify_shared_clear_width_two_tall.js)・[実行ログ](results/shared-clear-first-event-research-xv-xviii.txt)

- [単調二層転送の高残数周期・部分包囲定理](proofs/shared-clear-monotone-tail-theorems.md)
- [単調尾部の有限比較例](verification/check_monotone_tail_examples.js)・[ログ](results/monotone-tail-examples.txt)

- [異種2×4区画の全勝敗](proofs/shared-budget-mixed-height-four-outcomes.md)
- [異種2×4の最小勝敗モノイド](proofs/shared-budget-mixed-height-four-minimal-monoid.md)
- [E/Q/Pの厳密値代数](proofs/shared-budget-eq-exact-algebra.md)
- [Q型個数の閾値合同](proofs/shared-budget-q-threshold-congruence.md)
- [混合勝敗・商の検算](verification/verify_shared_budget_mixed_height_four.js)・[ログ](results/shared-budget-mixed-height-four.txt)
- [E/Q厳密値の検算](verification/verify_shared_budget_eq_values.js)・[ログ](results/shared-budget-eq-values.txt)

- [共有予算U型区画群の厳密値・最小勝敗モノイド](proofs/shared-budget-u-component-monoid.md)
- [共有予算U型の検算](verification/verify_shared_budget_u_components.js)・[実行ログ](results/shared-budget-u-components.txt)

- [2×4・2×9の厳密値とup/star評価](proofs/shared-clear-width-two-up-values.md)
- [up値の検算](verification/verify_width_two_up_values.py)・[実行ログ](results/width-two-up-values.txt)

- [幅2・高さ6の厳密値と非周期性](proofs/shared-clear-width-two-height-six-nonperiodic-values.md)
- [2×6厳密値の検算](verification/verify_width_two_height_six_values.py)・[実行ログ](results/width-two-height-six-values.txt)

- [残数差付き一様比較証明](proofs/shared-clear-shifted-comparison-certificates.md)

- [一様整数包囲と消去境界のConway優越](proofs/shared-clear-uniform-bounds-and-exit-dominance.md)

- [活性列・穴和集合の統合商](proofs/shared-clear-active-hole-union-quotient.md)

- [穴和集合による厳密局面商](proofs/shared-clear-hole-union-quotient.md)
- [Conway値の有限比較周期定理](proofs/shared-clear-conway-comparison-periodicity.md)

- [shared-clear-boundary-algebra.md](proofs/shared-clear-boundary-algebra.md) — 正残数の境界消去モノイド・局所差分・共有資源合成
- [verify_shared_clear_boundary_algebra.py](verification/verify_shared_clear_boundary_algebra.py)
- [shared-clear-boundary-algebra.txt](results/shared-clear-boundary-algebra.txt)

- [finite-clear-budget-recurrence.md](proofs/finite-clear-budget-recurrence.md)
- [general-compact-clear-structure.md](proofs/general-compact-clear-structure.md)
- [general-reset-theorem.md](proofs/general-reset-theorem.md)
- [low-compact-reset-height-two.md](proofs/low-compact-reset-height-two.md)
- [period-two-5x3.md](proofs/period-two-5x3.md)
- [periodicity.md](proofs/periodicity.md)
- [rectangle-four-by-three.md](proofs/rectangle-four-by-three.md)

## 幅2〜5・局所評価と合成

- [square-free-four-resource-multiple-of-three.md](proofs/square-free-four-resource-multiple-of-three.md)
- [square-free-packing-defect-and-asymptote.md](proofs/square-free-packing-defect-and-asymptote.md)
- [verify_four_resource_multiple_of_three.py](verification/verify_four_resource_multiple_of_three.py)
- [verify_four_resource_physical.py](verification/verify_four_resource_physical.py)
- [verify_packing_defect.py](verification/verify_packing_defect.py)
- [verify_general_packing_asymptote.py](verification/verify_general_packing_asymptote.py)
- [four-resource-multiple-of-three.txt](results/four-resource-multiple-of-three.txt)
- [general-packing-asymptote.txt](results/general-packing-asymptote.txt)

- [square-free-partition-and-numeric-threshold.md](proofs/square-free-partition-and-numeric-threshold.md)
- [square-free-weighted-packing.md](proofs/square-free-weighted-packing.md)
- [square-free-three-resource-columns.md](proofs/square-free-three-resource-columns.md)
- [verify_numeric_threshold.py](verification/verify_numeric_threshold.py)
- [verify_weighted_packing.py](verification/verify_weighted_packing.py)
- [verify_three_resource.py](verification/verify_three_resource.py)
- [numeric-threshold.txt](results/numeric-threshold.txt)
- [weighted-packing.txt](results/weighted-packing.txt)
- [three-resource.txt](results/three-resource.txt)

- [cold-hot-star-critical-closure.md](proofs/cold-hot-star-critical-closure.md)
- [square-free-no-escape-numeric-theorem.md](proofs/square-free-no-escape-numeric-theorem.md)
- [general-switch-ladder-translation.md](proofs/general-switch-ladder-translation.md)
- [verify_cold_critical_and_square_free.py](verification/verify_cold_critical_and_square_free.py)
- [verify_square_free_and_switch_translation.py](verification/verify_square_free_and_switch_translation.py)
- [cold-critical-and-square-free.txt](results/cold-critical-and-square-free.txt)

- [width-two-all-heights-exact.md](proofs/width-two-all-heights-exact.md)
- [width-two-cold-basis-and-separation.md](proofs/width-two-cold-basis-and-separation.md)
- [width-two-complete-coefficient-evaluator.md](proofs/width-two-complete-coefficient-evaluator.md)
- [verify_width_two_all_exact.py](verification/verify_width_two_all_exact.py)
- [verify_width_two_cold_basis.py](verification/verify_width_two_cold_basis.py)
- [verify_cold_hot_separation.py](verification/verify_cold_hot_separation.py)
- [width_two_coefficient_evaluator.py](verification/width_two_coefficient_evaluator.py)
- [verify_width_two_coefficient_evaluator.py](verification/verify_width_two_coefficient_evaluator.py)
- [width-two-all-exact.txt](results/width-two-all-exact.txt)
- [width-two-cold-basis.txt](results/width-two-cold-basis.txt)
- [width-two-coefficient-evaluator.txt](results/width-two-coefficient-evaluator.txt)

- [multilevel-switch-boundary.md](proofs/multilevel-switch-boundary.md)
- [decorated-switch-torsion-algebra.md](proofs/decorated-switch-torsion-algebra.md)
- [verify_multilevel_switch_boundary.py](verification/verify_multilevel_switch_boundary.py)
- [verify_decorated_switch_algebra.py](verification/verify_decorated_switch_algebra.py)
- [verify_decorated_switch_dominance.py](verification/verify_decorated_switch_dominance.py)
- [multilevel-switch-boundary.txt](results/multilevel-switch-boundary.txt)
- [decorated-switch-algebra.txt](results/decorated-switch-algebra.txt)
- [decorated-switch-dominance.txt](results/decorated-switch-dominance.txt)

- [width-three-switch-center-decomposition.md](proofs/width-three-switch-center-decomposition.md)
- [width-three-switch-ladder-complete.md](proofs/width-three-switch-ladder-complete.md)
- [verify_width_three_switch_center.py](verification/verify_width_three_switch_center.py)
- [verify_width_three_switch_ladder_complete.py](verification/verify_width_three_switch_ladder_complete.py)
- [width-three-switch-center.txt](results/width-three-switch-center.txt)
- [width-three-switch-ladder-complete.txt](results/width-three-switch-ladder-complete.txt)

- [width-three-all-minimum-period-and-gap-saturation.md](proofs/width-three-all-minimum-period-and-gap-saturation.md)
- [width-three-ten-numeric-types.md](proofs/width-three-ten-numeric-types.md)
- [verify_width_three_all_minimum_period.py](verification/verify_width_three_all_minimum_period.py)
- [verify_width_three_large_gap.py](verification/verify_width_three_large_gap.py)
- [verify_width_three_ten_numeric_types.py](verification/verify_width_three_ten_numeric_types.py)
- [width-three-all-minimum-period.txt](results/width-three-all-minimum-period.txt)
- [width-three-large-gap.txt](results/width-three-large-gap.txt)
- [width-three-ten-numeric-types.txt](results/width-three-ten-numeric-types.txt)

- [width-three-central-period-four.md](proofs/width-three-central-period-four.md)
- [width-three-numeric-period-context-counterexample.md](proofs/width-three-numeric-period-context-counterexample.md)
- [verify_width_three_central_period_four.py](verification/verify_width_three_central_period_four.py)
- [verify_width_three_period_counterexample.py](verification/verify_width_three_period_counterexample.py)
- [width-three-central-period-four.txt](results/width-three-central-period-four.txt)
- [width-three-period-counterexample.txt](results/width-three-period-counterexample.txt)

- [width-three-central-five-eight-numeric-profile.md](proofs/width-three-central-five-eight-numeric-profile.md)
- [width-three-all-central-outcomes.md](proofs/width-three-all-central-outcomes.md)
- [verify_width_three_central_five_eight.py](verification/verify_width_three_central_five_eight.py)
- [verify_width_three_all_central_outcomes.py](verification/verify_width_three_all_central_outcomes.py)
- [width-three-central-five-eight.txt](results/width-three-central-five-eight.txt)
- [width-three-all-central-outcomes.txt](results/width-three-all-central-outcomes.txt)

- [width-three-low-columns-exact-and-bounds.md](proofs/width-three-low-columns-exact-and-bounds.md)
- [width-three-central-four-center.md](proofs/width-three-central-four-center.md)
- [verify_width_three_low_columns.py](verification/verify_width_three_low_columns.py)
- [verify_width_three_central_four.py](verification/verify_width_three_central_four.py)
- [width-three-low-columns.txt](results/width-three-low-columns.txt)
- [width-three-central-four.txt](results/width-three-central-four.txt)

- [multilevel-two-response-product-order.md](proofs/multilevel-two-response-product-order.md)
- [verify_multilevel_product.py](verification/verify_multilevel_product.py)
- [multilevel-product.txt](results/multilevel-product.txt)

- [two-response-ladder-product-order.md](proofs/two-response-ladder-product-order.md)
- [verify_two_response_product.py](verification/verify_two_response_product.py)
- [two-response-product.txt](results/two-response-product.txt)

- [mixed-ladder-lexicographic-group.md](proofs/mixed-ladder-lexicographic-group.md)
- [width-three-escape-order.md](proofs/width-three-escape-order.md)
- [verify_mixed_ladder_and_escape.py](verification/verify_mixed_ladder_and_escape.py)
- [mixed-ladder-and-escape.txt](results/mixed-ladder-and-escape.txt)

- [width-three-infinitesimal-hierarchy.md](proofs/width-three-infinitesimal-hierarchy.md)
- [common-right-ladder-lexicographic.md](proofs/common-right-ladder-lexicographic.md)
- [verify_width_three_infinitesimal_hierarchy.py](verification/verify_width_three_infinitesimal_hierarchy.py)
- [verify_common_right_ladder_lexicographic.py](verification/verify_common_right_ladder_lexicographic.py)
- [width-three-infinitesimal-hierarchy.txt](results/width-three-infinitesimal-hierarchy.txt)
- [common-right-ladder-lexicographic.txt](results/common-right-ladder-lexicographic.txt)

- [width-two-centered-seven-element-algebra.md](proofs/width-two-centered-seven-element-algebra.md)
- [verify_width_two_centered_seven.py](verification/verify_width_two_centered_seven.py)
- [width-two-centered-seven.txt](results/width-two-centered-seven.txt)

- [width-two-universal-infinitesimal.md](proofs/width-two-universal-infinitesimal.md)
- [verify_width_two_infinitesimal.py](verification/verify_width_two_infinitesimal.py)
- [width-two-infinitesimal.txt](results/width-two-infinitesimal.txt)

- [width-two-minimum-six-eight-exact.md](proofs/width-two-minimum-six-eight-exact.md)
- [verify_width_two_minimum_six_eight.py](verification/verify_width_two_minimum_six_eight.py)
- [width-two-minimum-six-eight.txt](results/width-two-minimum-six-eight.txt)

- [width-two-minimum-five-exact.md](proofs/width-two-minimum-five-exact.md)
- [verify_width_two_minimum_five.py](verification/verify_width_two_minimum_five.py)

- [capped-height-barrier.md](proofs/capped-height-barrier.md)
- [local-width-reduction.md](proofs/local-width-reduction.md)
- [low-core-capacity-and-width-two-response.md](proofs/low-core-capacity-and-width-two-response.md)
- [protected-column-one-square.md](proofs/protected-column-one-square.md)
- [protected-column-square-budget-correction.md](proofs/protected-column-square-budget-correction.md)
- [width-five-classification.md](proofs/width-five-classification.md)
- [width-five-h7-one-square.md](proofs/width-five-h7-one-square.md)
- [width-five-positive-budget-structure.md](proofs/width-five-positive-budget-structure.md)
- [width-five-rectangles-analytic.md](proofs/width-five-rectangles-analytic.md)
- [width-four-adjacent-four-pair.md](proofs/width-four-adjacent-four-pair.md)
- [width-four-distance-two-four-pair.md](proofs/width-four-distance-two-four-pair.md)
- [width-four-end-four-pair.md](proofs/width-four-end-four-pair.md)
- [verify_width_four_distance_two_four_pair.py](verification/verify_width_four_distance_two_four_pair.py)
- [width-four-barrier.md](proofs/width-four-barrier.md)
- [width-four-budget-families.md](proofs/width-four-budget-families.md)
- [width-four-end-one-congruence.md](proofs/width-four-end-one-congruence.md)
- [width-four-interior-one.md](proofs/width-four-interior-one.md)
- [width-four-minimum-four-left-pair.md](proofs/width-four-minimum-four-left-pair.md)
- [width-four-minimum-four-shared-pair.md](proofs/width-four-minimum-four-shared-pair.md)
- [width-four-minimum-three.md](proofs/width-four-minimum-three.md)
- [width-four-minimum-two.md](proofs/width-four-minimum-two.md)
- [width-four-period-four-lower-bound.md](proofs/width-four-period-four-lower-bound.md)
- [width-three-local-response.md](proofs/width-three-local-response.md)
- [width-three-mod4-exact.md](proofs/width-three-mod4-exact.md)
- [width-three-one-reserve.md](proofs/width-three-one-reserve.md)
- [width-two-no-clear.md](proofs/width-two-no-clear.md)
- [width-two-pooled-responses.md](proofs/width-two-pooled-responses.md)
- [width-two.md](proofs/width-two.md)

## 7×7の補題・S費用・戦略の詳細

- [empty-board-left-first-lower-bound-2.md](proofs/empty-board-left-first-lower-bound-2.md)
- [empty-board-right-first-lower-bound-3.md](proofs/empty-board-right-first-lower-bound-3.md)
- [seven-direct-patterns.md](proofs/seven-direct-patterns.md)
- [seven-four-column-sum.md](proofs/seven-four-column-sum.md)
- [seven-policy-simplification.md](proofs/seven-policy-simplification.md)
- [seven-progress.md](proofs/seven-progress.md)
- [seven-reserve.md](proofs/seven-reserve.md)
- [seven-right-first-upper3.md](proofs/seven-right-first-upper3.md)
- [seven-shape-reduction.md](proofs/seven-shape-reduction.md)
- [seven-square-strategy-analysis.md](proofs/seven-square-strategy-analysis.md)
- [seven-three-squares.md](proofs/seven-three-squares.md)
- [seven-two-rounds.md](proofs/seven-two-rounds.md)
- [seven-v2-h123-one-square.md](proofs/seven-v2-h123-one-square.md)
- [seven-v2-h35-two-square.md](proofs/seven-v2-h35-two-square.md)
- [seven-v2-h456-two-square.md](proofs/seven-v2-h456-two-square.md)
- [seven-v2-h57-two-square.md](proofs/seven-v2-h57-two-square.md)
- [seven-v2-lower-bound.md](proofs/seven-v2-lower-bound.md)
- [seven-v2-repaired-upper-bound.md](proofs/seven-v2-repaired-upper-bound.md)
- [seven-v2-s34-s45-two-square.md](proofs/seven-v2-s34-s45-two-square.md)
- [seven-v2-s56-two-square.md](proofs/seven-v2-s56-two-square.md)
- [seven-v2-s67-two-square.md](proofs/seven-v2-s67-two-square.md)
- [seven-v2-upper-bound-partial.md](proofs/seven-v2-upper-bound-partial.md)

## 研究ノート・監査・予想

- [2026-12-11-local-width-structural.md](research-notes/2026-12-11-local-width-structural.md)
- [2026-12-11-low-core-mod5.md](research-notes/2026-12-11-low-core-mod5.md)
- [2026-12-11-square-four-certificate-audit.md](research-notes/2026-12-11-square-four-certificate-audit.md)
- [2026-12-11-square-four-r3-frontier.md](research-notes/2026-12-11-square-four-r3-frontier.md)
- [2026-12-11-upper-bound-audit.md](research-notes/2026-12-11-upper-bound-audit.md)
- [2026-12-11-width-five-by-four-positive-clear.md](research-notes/2026-12-11-width-five-by-four-positive-clear.md)
- [2026-12-11-width-five-positive-clear-reduction.md](research-notes/2026-12-11-width-five-positive-clear-reduction.md)
- [2026-12-11-width-four-five-unification.md](research-notes/2026-12-11-width-four-five-unification.md)
- [2026-12-11-width-four-followup.md](research-notes/2026-12-11-width-four-followup.md)
- [2026-12-11-width-four-low-minima.md](research-notes/2026-12-11-width-four-low-minima.md)
- [2026-12-11-width-four-uniform-period5-conjecture.md](research-notes/2026-12-11-width-four-uniform-period5-conjecture.md)
- [2026-12-11-width-three-exact.md](research-notes/2026-12-11-width-three-exact.md)
- [empty-board-fr3-upper-search.md](research-notes/empty-board-fr3-upper-search.md)
- [no-clear-2-3-2-analytic.md](research-notes/no-clear-2-3-2-analytic.md)
- [width-five-barrier.md](research-notes/width-five-barrier.md)
- [width-four-minimum-four-symmetric-family.md](research-notes/width-four-minimum-four-symmetric-family.md)
- [width-four-minimum-one-obstruction.md](research-notes/width-four-minimum-one-obstruction.md)

## 結果・証明書・ログ

- [capped-height-barrier.md](results/capped-height-barrier.md)
- [claimed-regions.md](results/claimed-regions.md)
- [computational-results.md](results/computational-results.md)
- [seven-314-shapes.txt](results/seven-314-shapes.txt)
- [seven-explicit-positive-strategy.txt](results/seven-explicit-positive-strategy.txt)
- [seven-explicit-zero-strategy.txt](results/seven-explicit-zero-strategy.txt)
- [seven-policy-compression.md](results/seven-policy-compression.md)
- [seven-progress.md](results/seven-progress.md)
- [seven-three-squares.md](results/seven-three-squares.md)
- [seven-two-rounds.md](results/seven-two-rounds.md)
- [square-four-rule-derived-recurrence-verification.txt](results/square-four-rule-derived-recurrence-verification.txt)
- [square-six-nonimpartial-verification.txt](results/square-six-nonimpartial-verification.txt)
- [verification-log.md](results/verification-log.md)
- [width-four-classification.md](results/width-four-classification.md)

## 検証コードと機械可読証明書

- [audit_zero_square_terminals.py](verification/audit_zero_square_terminals.py)
- [capped_height_barrier.cpp](verification/capped_height_barrier.cpp)
- [discover_width_four_uniform_period5.py](verification/discover_width_four_uniform_period5.py)
- [empty_board_fl2_lower_bound.py](verification/empty_board_fl2_lower_bound.py)
- [empty_board_fr3_lower_bound.py](verification/empty_board_fr3_lower_bound.py)
- [height_vector_solver.py](verification/height_vector_solver.py)
- [impartial_5x5_period.py](verification/impartial_5x5_period.py)
- [period_two_5x3.py](verification/period_two_5x3.py)
- [seven_direct_patterns.cpp](verification/seven_direct_patterns.cpp)
- [seven_policy_compression.cpp](verification/seven_policy_compression.cpp)
- [seven_progress_certificate.cpp](verification/seven_progress_certificate.cpp)
- [seven_reserve.cpp](verification/seven_reserve.cpp)
- [seven_right_first_upper3_certificate.json](verification/seven_right_first_upper3_certificate.json)
- [seven_right_first_upper3_exact_width3_certificate.json](verification/seven_right_first_upper3_exact_width3_certificate.json)
- [seven_right_first_upper3_local_width5_certificate.json](verification/seven_right_first_upper3_local_width5_certificate.json)
- [seven_right_first_upper3_mod5_certificate.json](verification/seven_right_first_upper3_mod5_certificate.json)
- [seven_right_first_upper3_structural_certificate.json](verification/seven_right_first_upper3_structural_certificate.json)
- [seven_right_first_upper3_width3_reserve_certificate.json](verification/seven_right_first_upper3_width3_reserve_certificate.json)
- [seven_right_first_upper3_width4_min2_certificate.json](verification/seven_right_first_upper3_width4_min2_certificate.json)
- [seven_shape_certificate.cpp](verification/seven_shape_certificate.cpp)
- [seven_square_certificate.cpp](verification/seven_square_certificate.cpp)
- [seven_square_strategy_analysis.cpp](verification/seven_square_strategy_analysis.cpp)
- [seven_three_squares.cpp](verification/seven_three_squares.cpp)
- [seven_two_rounds.cpp](verification/seven_two_rounds.cpp)
- [seven_v2_h123_one_square.py](verification/seven_v2_h123_one_square.py)
- [seven_v2_h35_two_square.py](verification/seven_v2_h35_two_square.py)
- [seven_v2_h456_two_square.py](verification/seven_v2_h456_two_square.py)
- [seven_v2_h57_two_square.py](verification/seven_v2_h57_two_square.py)
- [seven_v2_repaired_certificate.json](verification/seven_v2_repaired_certificate.json)
- [seven_v2_s34_s45_two_square.py](verification/seven_v2_s34_s45_two_square.py)
- [seven_v2_s56_two_square.py](verification/seven_v2_s56_two_square.py)
- [seven_v2_s67_two_square.py](verification/seven_v2_s67_two_square.py)
- [square_4x4_certificate.py](verification/square_4x4_certificate.py)
- [verify_local_width_reduction.py](verification/verify_local_width_reduction.py)
- [verify_low_core_and_mod5.py](verification/verify_low_core_and_mod5.py)
- [verify_seven_right_first_upper3.py](verification/verify_seven_right_first_upper3.py)
- [verify_seven_v2_repaired.py](verification/verify_seven_v2_repaired.py)
- [verify_square_four_classification_certificate.py](verification/verify_square_four_classification_certificate.py)
- [verify_square_four_rule_derived_recurrence.py](verification/verify_square_four_rule_derived_recurrence.py)
- [verify_structural_pruning.py](verification/verify_structural_pruning.py)
- [verify_width_four_adjacent_four_pair.py](verification/verify_width_four_adjacent_four_pair.py)
- [verify_width_four_end_one_congruence.py](verification/verify_width_four_end_one_congruence.py)
- [verify_width_four_end_one_full.py](verification/verify_width_four_end_one_full.py)
- [verify_width_four_interior_one.py](verification/verify_width_four_interior_one.py)
- [verify_width_four_low_minima.py](verification/verify_width_four_low_minima.py)
- [verify_width_four_minimum_four_family.py](verification/verify_width_four_minimum_four_family.py)
- [verify_width_four_minimum_four_left_pair.py](verification/verify_width_four_minimum_four_left_pair.py)
- [verify_width_four_minimum_four_reduction.py](verification/verify_width_four_minimum_four_reduction.py)
- [verify_width_four_minimum_four_shared_pair.py](verification/verify_width_four_minimum_four_shared_pair.py)
- [verify_width_four_minimum_two.py](verification/verify_width_four_minimum_two.py)
- [verify_width_four_period_four_lower_bound.py](verification/verify_width_four_period_four_lower_bound.py)
- [verify_width_four_shared_pair_h_repair.py](verification/verify_width_four_shared_pair_h_repair.py)
- [verify_width_three_exact.py](verification/verify_width_three_exact.py)
- [width_five_by_four_nonimpartial_hybrid.py](verification/width_five_by_four_nonimpartial_hybrid.py)
- [width_five_classification.py](verification/width_five_classification.py)
- [width_five_h5_hybrid_all_budgets.py](verification/width_five_h5_hybrid_all_budgets.py)
- [width_five_h5_strategy_reduction.py](verification/width_five_h5_strategy_reduction.py)
- [width_five_h7_one_square.py](verification/width_five_h7_one_square.py)
- [width_six_square_nonimpartial.py](verification/width_six_square_nonimpartial.py)

## CIとその他

- [verify-square-four.yml](.github/workflows/verify-square-four.yml)
- [verify-square-six.yml](.github/workflows/verify-square-six.yml)

## 整理前の履歴

- [README固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/README.md)
- [未解決問題固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/OPEN-PROBLEMS.md)

## 追加：評価代数

- [幅2以下の5元評価代数](proofs/width-two-evaluation-monoid.md)
- [独立検算](verification/verify_width_two_evaluation_monoid.py)

- [幅3・正方形不能局面の厳密値](proofs/width-three-no-square-game-values.md)
- [独立検算器](verification/verify_width_three_no_square_values.py)

- [幅2・3の低い列の厳密値](proofs/width-two-three-low-exact-values.md)
- [独立検算器](verification/verify_width_two_three_low_values.py)

## 二相正方形評価・隔離区画階層（`two-phase` 統合群）

`research/two-phase-square-evaluation` 統合により `proofs/two-phase-*.md`（109 件）および `verification/verify_two_phase_*`（73 件）を収録。主な到達点：

- [5×5 残数0完全評価](proofs/two-phase-five-zero-clear-complete.md)・[検算](verification/verify_two_phase_five_complete.py)
- [5×5 低圧縮 179 形 $r=1$ 左手番完全分類](proofs/two-phase-five-low-r1-left-complete.md)・[検算](verification/verify_two_phase_five_low_r1_left_complete.py)
- [5×5 低圧縮 179 形 $r=1$ 右手番・両手番完全分類](proofs/two-phase-five-low-r1-right-complete.md)・[検算](verification/verify_two_phase_five_low_r1_right_complete.py)
- [多幅 $A/\uparrow/Z/\text{nimber}$ 群の完全 $O(1)$ 勝敗・半順序代数](proofs/two-phase-multiwidth-A-up-Z-complete-order.md)・[検算](verification/verify_two_phase_multiwidth_A_up_Z_complete.py)
- [残数 1・一般隔離区画の差分値木合同と混合カットモノイド](proofs/two-phase-budget-one-general-compartment-reduction.md)・[検算](verification/verify_two_phase_budget_one_general.py)
- [任意共有予算 $r \ge 0$ の階層連鎖木合同と $\equiv_1$ 対 $\equiv_{\ge 2}$ の双方向非単調性](proofs/two-phase-arbitrary-budget-compartment-hierarchy.md)・[検算](verification/verify_two_phase_arbitrary_budget_compartments.py)
