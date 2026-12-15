# 定理一覧と証明の水準

[README](README.md) / [数理モデル](THEORY.md) / [今後の方向性](OPEN-PROBLEMS.md) / [全ファイル索引](INDEX.md)

2026-12-15 更新。A=構造的な解析証明（表なし）、B=有限戦略・有限状態証明書、C=計算による予想/報告。以下は各文書の主張する証明とその水準の整理であり、旧文書の全件新規査読を主張するものではない。旧ノートで「未完成」と書かれた問題は、後続証明書があればその水準に限って更新する。

## 1. 非不偏・正方形・空盤面

| サイズ | 全有限rの勝敗 | 水準 | 正本 |
|---|---|---|---|
| 3×3 | L | A | [3×3直接証明](proofs/square-board-3x3-4x4.md) |
| 4×4 | L:0〜3、P:4〜7、R:8以上 | B | [全r明示戦略](proofs/square-four-all-clears-direct-strategy.md) |
| 5×5 | R:0、L:1以上 | A | [完全無表・純解析証明](proofs/shared-clear-five-empty-pure-level-a.md)（参考：[9盤面$\mathbb{Z}_2^2$核自給証明](proofs/shared-clear-five-empty-level-a.md)・[旧71行明示戦略](proofs/square-five-all-clears-direct-strategy.md)） |
| 6×6 | N:0、R:1以上 | B | [全r明示戦略](proofs/square-six-all-clears-direct-strategy.md) |
| 7×7 | L | B | [全r明示戦略](proofs/seven-all-clears-direct-strategy.md) |

戦略表の規模：4×4は390行（887展開条件）、5×5は[完全無表・純解析証明](proofs/shared-clear-five-empty-pure-level-a.md)により**戦略表 0 行（水準 A）**を達成（不変族 $\mathcal{F}^* = B_{\mathrm{clean}} \cup \mathcal{E}_2$ 上の単一規則 $\Phi_{\ge 3}$・$\Phi_2$・補題 1〜8 のみ；旧版は 71 行＋外部基底証明→33 行自給表）、6×6は8,704行、局所定理による[圧縮版](proofs/square-six-all-clears-local-compression-table.md)は5,007行。7×7は正残数395条件・残数0の23,263行（[正残数](results/seven-explicit-positive-strategy.txt)・[終盤](results/seven-explicit-zero-strategy.txt)）。これらの行数は表現形式が異なるため直接の計算量比較には使わない。7×7の証明は正方形使用数の最適上限3を同時に保証するものではない。

### 不偏版

| サイズ | 結果 | 水準・証明 |
|---|---|---|
| 3×3 | 全有限rでN；厳密SG値は全rで常に3（周期1、最大SG 3） | A：[直接証明](proofs/square-board-3x3-4x4.md)・[SG値分類](proofs/impartial-square-sg-values-345.md) |
| 4×4 | P/N：r=0〜5でN、6〜28でP、r>=14で最小周期33。厳密SG：r>=42で最小周期66（=2×33、全状態表r>=52、最大SG 7） | B＋A：[完全分類](proofs/square-four-full-r-classification.md)・[SG値分類](proofs/impartial-square-sg-values-345.md)・[O(1)評価器](evaluation/impartial-square-sg.py) |
| 5×5 | P/N：空r>=337・全表r>=365で最小周期930。厳密SG：空r>=877・全表r>=910で最小周期930（最大SG 9） | B＋A：[周期930証明](proofs/impartial-five-by-five-period-930.md)・[SG値分類](proofs/impartial-square-sg-values-345.md)・[O(1)評価器](evaluation/impartial-square-sg.py) |
| 6×6・7×7 | 本一覧では全r証明を確定していない | 未解決 |

4×4のr=14〜46のPは14〜28,32,36〜39、その他N。4×4ではSG最小周期がP/N周期33から66へ倍化するため通常選言和ではmod 33同値にならない（例：G(66)+G(99)=*1⊕*5=*4）。5×5ではSG最小周期は930のまま過渡域がr=337→877へ大幅に延長する。

## 2. 任意幅・高さの共通定理（A）

- [有限性・最終周期性](proofs/periodicity.md)：(r,空きマス数) の辞書式順位と勝敗表の二層漸化式。
- [消去写像・安定盤面数・右の消去強制](proofs/general-compact-clear-structure.md)：一手最大2消去、コンパクト消去写像の冪等性、安定状態の数え上げ。
- [有限状態帰納法](proofs/finite-clear-budget-recurrence.md)：固定点と周期の十分条件。今回の整理で固定点の条件を修正。
- [一般リセット定理](proofs/general-reset-theorem.md)：消去なしの高さ障壁から全rへ帰着。
- [低高さリセット](proofs/low-compact-reset-height-two.md)：占有高さ2以下の局所応手と基底への帰着（勝敗の基底は別証明）。
- [THEORY.md](THEORY.md)：SG表の最終周期性の一般証明、Conway値、独立和の条件。

### 共有消去資源の評価・合成（A）

- [共有消去残数の境界付き評価代数](proofs/shared-clear-boundary-algebra.md)：端各3列の元/残存マスク・残存数・消去信号の結合モノイド（任意分割、1イベント）。正残数安定盤面の全後続を3背景＋最大15列パッチで記述し、差分生成O(wh)。
- 同論文の5×5実到達反例：全r単独値と空き高さの一致は物理連結時の勝敗を保存しない。
- 永久分離幅1区画・高さ6以上の共有予算サブモデル：整数値Q+2r−δ（r≥1）、合成(加算,min)。元の障壁なし正方形の一般ゲーム値公式ではない。
- [検算コード](verification/verify_shared_clear_boundary_algebra.py)・[実行ログ](results/shared-clear-boundary-algebra.txt)：反例の到達/終端枝、2,400組の三分割、36,847合法着手を確認。一般証明は解析的。

- [穴和集合による厳密局面商](proofs/shared-clear-hole-union-quotient.md)：全合法着手と外部詰めを保存する集合式、全rでのConway値一致、端3列の追加による物理連結合同。6×6実到達例、幅7以上で指数的同値類を構成。三分割1200組・着手残数30,897件を実行検算。
- [Conway値の有限比較周期定理](proofs/shared-clear-conway-comparison-periodicity.md)：有限個の任意短いConway比較文脈で一様な最終周期性。固定盤面の全r値列が最終周期的であることと標準形birthdayの一様有界性は同値。一般証明は解析的、具体的な標準形の上界は未解決。

- [活性列・穴和集合の統合商](proofs/shared-clear-active-hole-union-quotient.md)：全有限r・任意幅高さの厳密遷移、物理連結合同、旧穴和集合商と活性窓署名の両方より厳密に粗いことを解析的に証明。任意安定入力の例、三分割1,800組・着手残数19,872件の照合。最小商や一般勝敗公式は未証明。

- [一様整数包囲と消去境界のConway優越](proofs/shared-clear-uniform-bounds-and-exit-dominance.md)：w>=2,h>=5の双方の消去強制、全rのConway値の整数包囲±floor(wh/3)（安定コンパクト）、任意生盤面で±(floor(wh/3)+floor((wh-|B|)/3))。出口変数による記号形式の単調性と出口集合包含による全正残数の優越、4×4実到達例。12,104安定コンパクト入力、49,940+1,236応手の実行照合。birthdayの一様有界性や一般勝敗公式は未解決。

- [残数差付き一様比較証明](proofs/shared-clear-shifted-comparison-certificates.md)：異なる残数・消費数、同成分応手を許す有限比較証明の整礎帰納定理（A）。同期比較の特殊形を4×4の231代表状態で探索し1,541順序対を保証（計算による候補発見）。実到達兄弟手の非自明な削減は未達。任意安定入力で厳密優越の直接例。

- [幅2・高さ6の厳密値と非周期性](proofs/shared-clear-width-two-height-six-nonperiodic-values.md)：元ルールの2×6空長方形でE_0=1、E_r=F_(2r−1)、F_0=1+*、F_(j+1)={2|F_j}。全rの解析的帰納証明。値は厳密増加、r>=2で2<E_r<3、birthday=2r+1。固定有限盤面のConway標準形の非周期性を証明（正方形は別問題）。[検算コード](verification/verify_width_two_height_six_values.py)・[実行ログ](results/width-two-height-six-values.txt)：1799件一致。

- [2×4・2×9の厳密値とup/star評価](proofs/shared-clear-width-two-up-values.md)：高さ4,9の幅2空盤面の全r値、C_j=1+j↑+(j偶数)*の等式、高さ6以上の共通6型再帰におけるup鎖継続の十分条件。通常独立和の(K,m,ε)評価は加算・xorで厳密合成。共有予算合成とは区別。[検算](verification/verify_width_two_up_values.py)・[実行ログ](results/width-two-up-values.txt)：498件一致。

- [共有予算U型区画群の厳密値・最小勝敗モノイド](proofs/shared-budget-u-component-monoid.md)：永久隔離2×4のU型(0,2)区画群に真の共有消去予算rを与え、個数kから全rの厳密Conway値・勝敗・必勝手を直接評価。固定r>=1の追加U型文脈で最小r+3元モノイド、r=0で偶奇群。一般正方形の物理連結への適用は未証明。[検算](verification/verify_shared_budget_u_components.js)・[実行ログ](results/shared-budget-u-components.txt)。

- [異種2×4区画の全勝敗](proofs/shared-budget-mixed-height-four-outcomes.md)・[異種2×4の最小勝敗モノイド](proofs/shared-budget-mixed-height-four-minimal-monoid.md)：永久隔離2×4のE/Q/U/P型群で全混合・全有限rの解析的勝敗公式と最小勝敗合成モノイド（r=0:5、r=1:11、r>=2:r+8類）。[検算](verification/verify_shared_budget_mixed_height_four.js)・[実行ログ](results/shared-budget-mixed-height-four.txt)。
- [E/Q/Pの厳密値代数](proofs/shared-budget-eq-exact-algebra.md)：Uなしの全混合で全rの厳密値、正残数の値一定性、繰り上がり付き合成と厳密値文脈における最小性。[検算](verification/verify_shared_budget_eq_values.js)・[実行ログ](results/shared-budget-eq-values.txt)。
- [Q型個数の閾値合同](proofs/shared-budget-q-threshold-congruence.md)：Uを含む混合で旧Q二個打消しの厳密反例、q>=rの偶奇合同とr+2ラベルによるQ成分圧縮。永久隔離モデル。仕切りなし正方形への一般化は未証明。

- [単調二層転送の高残数周期・部分包囲定理](proofs/shared-clear-monotone-tail-theorems.md)：仕切りなし任意幅高さ、単調二層写像の比較可能性による周期閉包・部分上下包囲・反鎖周期上界。有限比較文脈も含む。4×4/5×5は有限比較例（C）。[検算](verification/check_monotone_tail_examples.js)・[ログ](results/monotone-tail-examples.txt)。

- [吸収境界ゲームの幅ランク](proofs/shared-clear-absorbing-width-rank.md)：吸収境界の左右別の幅ランク、局所手除去、任意正残数の上下界。吸収基底の成立は別証明。102,956条件照合。
- [初回消去の相互作用グラフと通常和](proofs/shared-clear-interaction-graph-absorption-sum.md)：原盤面の初回消去相互作用グラフの動的分割、整数時計を使った吸収勝敗の通常和。一般出口は占有数差分で保持。5,840勝敗照合。
- [弱支持列ランクとH不能区間](proofs/shared-clear-weak-support-rank.md)：非消去V/Sは弱支持列数を減らし、Hは高々2増やす。任意出口値でH不能成分の局所深さは幅+1以下。22,729最大長条件照合。
- [高さ14以上の幅2全コンパクト型の整数比較](proofs/shared-clear-width-two-tall-infinitesimals.md)：全r・h>=14の十一型は1+無限小。正残数の1との厳密比較を少数例外まで完全分類。通常独立和の限定評価。3,267比較、26,136包囲条件照合。[実行ログ](results/shared-clear-first-event-research-xv-xviii.txt)。

- [占有数7打切り合同](proofs/shared-clear-saturated-count-congruence.md)：r>=2の安定盤面の厳密占有数打切り商（既存セル損失<=3、Dの4打切り不変性）。安定連結合同、r=1への反例、算術上の閾値の鋭さ。97,989合法手照合。
- [一般消去出口のラベル付きゲーム積](proofs/shared-clear-labelled-exit-product.md)：相互作用成分の現在占有数・出口ラベルの可換結合積。任意の共有残数・継続値への厳密評価と文脈優越。520形式比較。
- [任意n>=7の正方形における着手除去族](proofs/shared-clear-square-local-dominance-family.md)：原ゲームの任意n>=7の安定入力族で全r>=2の右S1除去。空からの到達は未証明。54盤面照合。[実行ログ](results/shared-clear-exit-research-xix-xxi.txt)。

- [実到達5×5の全残数着手優越](proofs/shared-clear-reachable-five-dominance.md)：空5×5から3手で到達する局面の右S3をH3が全有限rで優越。共通S1の左右条件と消去集合の直接証明。
- [合法着地高・支持長による厳密局面商](proofs/shared-clear-landing-envelope-quotient.md)：単独安定盤面の旧統合商より厳密に粗い全rの署名、境界5列付き安定連結、r=0の合法足跡容量商。59,607遷移条件、16,000連結条件照合。[検算ログ](results/shared-clear-landing-envelope.txt)。

- [5×5コンパクト起点の無消去長4](proofs/shared-clear-five-compact-epoch-four.md)：全コンパクト起点・両手番の無消去長4を解析証明。r=1の実到達局面は既存r=0式との接続で固定深さ評価。[検算](verification/verify_five_compact_epoch_four.js)・[ログ](results/five-compact-epoch-four.txt)：1238起点条件、3496閉包条件。
- [幅5・高さ3列の降下ランク](proofs/shared-clear-five-high-column-descent.md)：h>=5、コンパクト境界の局所降下、十分な予算で高さ2以下へ帰着。高残数勝敗の基底は別問題。[検算](verification/verify_five_high_column_descent.js)・[ログ](results/five-high-column-descent.txt)：12320応手。

- [幅5低コンパクトの総占有数降下と有界帰還](proofs/shared-clear-five-low-mass-descent.md)：幅5・高さh>=5、占有高さ0..2の安定コンパクト右手番で総占有数M>4なら、右の任意手への局所左応手でMを厳密減少できる。ただし10202（反転含む）へのH345のみ一時増加し、21202を経由して高々3往復でM<=4へ戻す。占有数収支により全179形からM<=4の94形（反転53類）へ最大11イベントで帰着。94形からも1〜8イベントで帰還できるので、連続8残数層の勝敗基底から全高残数を帰納できる。基底は未証明で、99類×3層より総条件数が減るとは限らない。最小閾値6や全正残数の閉形式は未完成。[検算](verification/verify_five_low_mass_descent.js)・[ログ](results/five-low-mass-descent.txt)：2,975通常/例外分岐、35補助形分岐、一致。

- [低コンパクト維持戦略の最小切替残数](proofs/shared-clear-five-low-reset-cutoff.md)・[任意手番での終盤切替](proofs/shared-clear-five-flexible-reset-cutoff.md)：一往復最大3イベントを解析証明。制約付き戦略の最小終盤切替残数を有限証明書B＋帰納で確定（右手番のみ空2、任意手番空1、全低3）。[旧検算](verification/verify_five_low_reset_cutoff.js)・[改良検算](verification/verify_five_flexible_reset_cutoff.js)。
- [消費3イベントの出口圧縮](proofs/shared-clear-five-three-event-boundary.md)（A）：h>=5でSの2消去条件、H消去出口、3イベント往復出口の総占有数3以下を幾何証明。第三層を反転29類に制限。[検算](verification/verify_five_three_event_boundary.js)・[ログ](results/five-three-event-boundary.txt)。

- [低占有量障壁と反復強制](proofs/shared-clear-five-reset-mass-obstruction.md)：R_1の最小占有量上限7、重み付き反復障壁（B＋A）。[検算](verification/verify_five_reset_mass_obstruction.js)・[ログ](results/five-reset-mass-obstruction.txt)。
- [六種位相マスクと周期4](proofs/shared-clear-five-reset-phase-algebra.md)：高残数r>=11の六種位相マスク・18支持条件、全境界成否の最小周期4（B＋A）。[検算](verification/verify_five_reset_phase_algebra.js)・[ログ](results/five-reset-phase-algebra.txt)。
- [全有限周期の応手障壁](proofs/shared-clear-five-reset-periodic-policy-obstruction.md)：余りのみの全予算統一応手は任意有限周期で不可能（B＋A）。[検算](verification/verify_five_reset_periodic_policy_obstruction.js)・[ログ](results/five-reset-periodic-policy-obstruction.txt)。
- [最小の正確残数観測帯](proofs/shared-clear-five-reset-minimal-exact-band.md)：右手番観測帯の最小q=6、最小p=2、q=7ならp=1（B＋A）。[検算](verification/verify_five_reset_minimal_exact_band.js)・[ログ](results/five-reset-minimal-exact-band.txt)。いずれもR_1制約付き戦略についての定理。

- [鋭い二点up境界](proofs/birthday-up-frontier.md)：全短いゲームの片側無限小条件に対する二点極大境界、鋭いbirthday障壁、有限独立和の二点包囲（A）。4/5の標準形下界の改善は研究ブランチのup成長定理B＋Aに依存。
- [4〜6正方形の生形式birthday](proofs/square-raw-birthday-456.md)・[7正方形の生形式birthday](proofs/seven-raw-birthday.md)：n=4〜7空正方形の全r生形式birthday=nr+floor(n²/3)、任意安定コンパクト起点の占有数補正上界（A）。
- [最大平均消去サイクルと最終アフィン周期](proofs/raw-birthday-maxplus.md)：任意固定安定盤面の生形式birthdayの有理傾きと最終アフィン周期（A）。標準形値そのものは別問題。

- [高残数正方形の厳密対比較・正規化残差](proofs/shared-clear-square-up-pair-comparison.md)：一般の厳密比較枝刈りと差の直積四閾値計算（A）。高残数4/5の残数差2以上の厳密優越（先行B＋A）、4の正規化残差25相異値・全数/up/ニム数比較の非加法合同反例（B）。標準形birthday下界の強化。
- [符号付き多成分和の単点XOR包囲](proofs/shared-clear-square-signed-multisum.md)：単点報酬/罰則の任意個XOR畳込み閉形式（A）、符号付き高残数4/5空盤面の通常独立和の7座標集計と厳密包囲。個別係数B依存。中心帯の完全比較・共有予算合成は未完成。

- [4×4の右可逆手と片側標準形](proofs/shared-clear-four-right-zero-reduction.md)：全r>=16の左2右2候補への厳密縮約、隣接単調性を仮定した右子0縮約（B＋A）。右子0負ゲームのF反復・反鎖順序代数（A）。有限r=16..40でG_r=F(A_r)を確認。標準形・正規化残差の全r構造は未完成。

- [4×4空盤面の厳密再帰式・標準形birthday](proofs/shared-clear-four-exact-root-recursion.md)：前稿の隣接単調性・端V優越の全r解決（B＋A）。r>=24の空盤面厳密標準形を二基底とF/Q操作で生成、r>=26の6位相再帰・標準形birthdayの厳密一次周期式・正規化残差無限性（B＋A）。[評価器](evaluation/four-empty-high.js)。任意局面の全評価代数とは区別。

- [4×4空盤面の正規化残差の完全順序・全シフト対比較](proofs/shared-clear-four-normalized-residual-order.md)：クラスK上のF/Qシフト代数（解析A）と固定781ノードDAG上の非循環有限間隙証明書（23/29状態ほか計22件、B＋A）により、全r,s>=15の正規化残差Z_r（同偶奇で厳密下降、異偶奇で常に比較不能）およびスター整列残差W_r（r,s>=16で⌊r/2⌋の厳密降順、{2k,2k+1}対のみ比較不能、r=15はW_15||W_16かつ他全超）の完全半順序、一様間隙−up<W_s−W_r<up、任意シフト対G_r対G_s+m up+e*のO(1)厳密比較公式を証明。全r=0..25が同一781ノードDAG内に収まることを確認し[全残数評価・比較器](evaluation/four-empty-all.js)を実装。1,710+550比較不一致0。

- [4×4全231盤面種の補助頂点ゼロ周期6標準形再帰・厳密birthday法則](proofs/shared-clear-four-all-boards-canonical-recursion.md)（B＋A）：全231到達可能安定種（0と−1も盤面種に内在）で231×231×21の2層比較表がr>=29で周期6閉包（2,241,162座標、定数82種）。4閾値カット記号一致（1,386/1,386）と厳密帰納仮定により、O(r)可逆連鎖（種11/6/128）を深さ2・ラグ3<=10で切断し、全231種・全r>=32の補助頂点ゼロ（最大ラグ2、6周期503新規頂点）標準形再帰と追い越しなし6ステップアフィンbirthday法則（位相非依存203種{0:82,6:24,7:45,12:52}＋位相依存28種16型）を証明。r=0..45全10,626件直接照合不一致0。[全盤面評価器](evaluation/four-all-boards.js)（全231種・任意BigInt r対応、2,079件＋10^18自己検算通過）。3成分以上の一般和・5×5・共有予算合成は別課題。

- [非不偏 5×5 全盤面の完全必勝理論](proofs/shared-clear-five-all-boards-winning-theory.md)（純解析 A ＋ 有限基底帰納 B＋A、2026-12-14）：任意の幅・高さ・穴あり盤面での普遍 2 波コンパクト化補題（A）、全 619 コンパクト 5×5 盤面（鏡映 328 類）の表不要 5 分岐 1 手消去応手「改良定理 A」（A；$d=2$ は鏡映 3 例 $(h_1,1,0,0,1)+H_3 \to V_5$ のみで着地先は単一列低コンパクト 3 盤面）および空列 $V$ の $d \in \{0,1\}$ 補題（A）を証明。二重独立検算済み $r \le 5$ 基底から、全 179 低コンパクトの鋭い必勝閾値 **$r=5$**、全 619 コンパクトの鋭い必勝閾値 **$r=6$**（$r=6$ で改良定理 A 0/585 失敗・右消去 0/1,711 失敗・空列 $V$ 0/328 失敗、**$r \ge 7$ は表・場合分け一切不要の純解析強帰納 A**）を確定し、旧 [高さ 3 列降下ランク](proofs/shared-clear-five-high-column-descent.md) の $r \ge k+90$ を鋭い 6 へ改善。さらに吸収消去固定点定理として、穴を含む**全任意安定 5×5 盤面**で $r \ge 8$（純解析 A；鋭い証人 $B^*=(11,2,27,17,11)$ は $r=7$ で $P$・$r \ge 8$ で $L$）、全 2,029 鏡映（3,993 生）到達可能安定盤面で鋭い **$r \ge 7$**（左 $d=2$ 障壁 0 件、$T_6 \neq T_7$ 厳密 5 状態）において $T_r = T_{\mathrm{abs}}$ を証明。高残数 $R$ 罠 36 鏡映（72 生）状態の 18＋18 閉形式分類、$r=0..7$ 全層分布と残数非単調性（左番 569・右番 396 反転）・鋭い単調化閾値 $r=5$ を確定。[独立二重エンジン検算](verification/verify_five_all_boards_winning.py)・[ログ](results/five-all-boards-winning.txt)・[全盤面表](results/five-all-boards-winning-table.json)・[$O(1)$ 全盤面評価器](evaluation/five-all-boards-win.py)（63,888 生到達検査＋$r=10^{100}$ 自己検算通過、相違 0）。5×5 の $r \ge 2$ 完全 Conway 標準形値および $r \le 5$ 基底の純解析圧縮は別課題。

- [非不偏 5×5 低残数域 $r=1 \sim 5$ の完全構造理論](proofs/shared-clear-five-low-budget-one-to-five-structure.md)（水準 B＋A、2026-12-14）：$r=1 \to 2 \to 3 \to 4 \to 5 \to 6$ の因果罠ピラミッド（左番敗北：低 4 $\to$ 低 2 $\to$ 低 0・高 3 のみ 7 $\to$ 唯一の `30203` $\to$ 0）を解明。$r=5$ 全 319 勝ちコンパクト（584 非消去右手）の無表 3 句規則（改良定理 A 565＋最左高さ 3 高列 $S$ 11＋低 2 句 8、0/584 失敗）、$r=4$ 全 96 勝ち低コンパクト（403 非消去右手）の無表 3 句規則（0/403 失敗・非消去応手 0 件、非空低左番は正列 $V$ で 98/98 勝ち）、$r=3$ 全 99 低コンパクト分類（右 $S$ 100% 1 手消去反証、非消去左 $S$ 応手は右 $H$ 厳密 10 組で全件右合法手 1 本・1 往復決着、唯一の無消去罠 `(2,0,2,0,2)+H2` は $S_1/S_4$ 即 0 左手詰み）、$r=2$ 全 99 低コンパクト分類（左番敗北 `02020, 20002` の 2 行 9 手即反証、4 個の $H_2$ 挟み込み詰み罠、17 組深さ 1 非消去応手）、および空 5×5 全 $r$ ポケット戦略を証明。[検算](verification/verify_five_low_budget_one_to_five.py)・[ログ](results/five-low-budget-one-to-five.txt)（相違 0）。高さ 3 コンパクト 229 類の $r=1..3$ 純解析分類は未完成。

- [非不偏 5×5 の純解析閉形式公式と構造的障壁定理](proofs/shared-clear-five-analytic-formulas.md)（水準 A / B＋A、2026-12-14）：**定理 1（純解析 A）**：全 $2^{25} = 33,554,432$ 任意安定 5×5 盤面の吸収消去ゲーム $T_{\mathrm{abs}}$（$r \ge 8$ 任意／$r \ge 7$ 到達可能）が最大 3 プライ閉形式 $(L_2, R_3)$（最大左敗北深さ 2・最大右勝利深さ 3）で完全に決定されることを 5 つの初等補題（最小セル単調性・スカイライン即時消去・行 4 正方形消去による隣接 $(3,3)/(0,3)$ 不在・空列数 $\le 2$・中央列天井補題）のみで無表証明（全 1,024 最小セル盤面・全 3,993 到達可能盤面・敵対的 2 空列穴盤面 1,715 個・乱数 20,000 盤面で不一致 0）。**定理 2（$r=0,1$ および空盤面 $r=1..3$ は純解析 A、一般 $B_1$ の $r \ge 2$ は B＋A）**：全 29 生（18 鏡映）二値盤面 $B_1 = \{0,1\}^5$ の 3 行閉形式公式を確立し、$r=1$ 全域を中央 `V` 距離 2 補題を含む 4 行純解析応手則（126 右手 0 エラー）で無表証明、さらに空 5×5 `00000` の $r=1,2$ 両手番・$r=3$ 左手番を無表証明。**定理 3（B＋A）**：全 16 生単一列盤面の全 $r$ 閉形式、$\mathcal{F}_{\le 1\text{-two}}$（96 生／53 鏡映）の $r \ge 3$ 必勝、および $r=3,4,5$ コンパクト各層の 0 FP / 0 FN 閉形式公式を確定。**定理 4（A＋B）**：厳密両手番コンパクト GFP（$r_0 \le 3$ 空、$r_0=4$ で 90）、相互 GFP（$r_0=1$ 空、$r_0=2$ で 26 鏡映核）、$B_1$ 単独 $d=1$ 5 段階崩壊、および非単調振動証人（`02020, 12001, 10201, 30203`）により、一般盤面 $r=1..3$ に単一単調公式が存在しない構造的理由を証明。[検算](verification/verify_five_analytic_formulas.py)・[ログ](results/five-analytic-formulas.txt)（相違 0）。コンパクト $r=5,6$ 基底と $B_1$ の $r=2,3$ 基底の完全水準 A 化は残課題。

- [非不偏 5×5 の純解析 $r \ge 6$ 帰納化と 9 盤面 $\mathbb{Z}_2^2$ 立方体核による空盤面全残数自給証明](proofs/shared-clear-five-empty-level-a.md)（水準 A / A 基盤＋33 行自給小基底、2026-12-14）：**定理 1（100% 純解析 A）**：全 619 コンパクト盤面における 2 波消去質量上界補題（`wave2_V`: 0 列 $\ge 3$、`wave2_H`: 全列 $\le 2$・0 列 $\ge 2$ より常に質量 $\le 6$、よって `(3,0,2,0,3)` 回避）および改良定理 A の $r=5$ $N$ 盤面回避補題（5 分岐すべてを純解析評価：`H(m=0) \le 5`, `H(m=1) \le 7`, `S(m=1) \le 7`, `H(m=2)` は全列 $\le 2$, `S(m=0) \le 8` かつ隣接 3 消去規約により `32003/30023` 回避）を証明し、全 619 コンパクト盤面の純解析強帰納閾値を $r \ge 7$ から鋭い **$r \ge 6$** へ引き下げ（$r=6$ 表不要）。**定理 2（水準 A 基盤＋33 行自給小基底）**：高さ 3 ゼロの 9 盤面低コンパクト核 $\mathcal{C}_9 = \{00000, 01000, 01010, 01100, 11010\} \cup \{(a,2,0,b,0) : a,b\in\{0,2\}\}$（偶立方体上 `H1:V4` が $b$ 反転、`H2:V1` が $a$ 反転）、全 $r \ge 2$ 一様初手 `S1 -> 22000`、および計 24 行の低残数境界（$r=3$ 9 行・$r=2$ 9 行・$r=1$ 非二値 6 行；$r=0$ 0 行・$B_1@1$ 0 行・外部戦略表ゼロ）のみで空 5×5 全 $r \ge 1$ 必勝を自給証明。[検算](verification/verify_five_empty_level_a.py)・[ログ](results/five-empty-level-a.txt)（0.18s、相違 0）。

- [非不偏 5×5 空盤面および不変族 $\mathcal{F}^* = B_{\mathrm{clean}} \cup \mathcal{E}_2$ の完全無表・純解析証明](proofs/shared-clear-five-empty-pure-level-a.md)（**完全水準 A**、2026-12-15）：空 5×5 の全有限残数分類（$r=0$: `R`、$r \ge 1$: `L`）を**ハードコード盤面表ゼロ（AST 監査 0 辞書）**の完全水準 A へ到達。閉形式不変族 $\mathcal{F}^* = B_{\mathrm{clean}} \cup \mathcal{E}_2$（29 生 / 18 鏡映盤面：二値 $B_1 \setminus \{10101, 10010, 01001\}$ の 26 生＋偶対核 $\mathcal{E}_2 = \{(a,2,0,2,0), (0,2,0,2,a)\}$ の 3 生）に対し、全 $r \ge 3$（$r=3$ と全 $r \ge 4$ を単一統一）を無表代数/幾何規則 $\Phi_{\ge 3}$（互いに素正方形恒等写像＋内側 `V` 補題・二値 `H` 局所パターン 6 条・$\mathcal{E}_2$ 4 行代数則；203/203 右手 0 失敗）で閉包させ、層 $r=2$ も無表規則 $\Phi_2$＋高さ 3 罠補題 $\mathcal{T}_3$（3 鏡映形・2 行規則）＋双塔 `NC:(3,3,0,3,3)`・中央壁 `NC:(1,3,3,3,1)` 補題（203/203 右手 0 失敗）で完全閉包。空盤面左手番は $r=1,2$ で `V3 -> (0,0,3,0,0)`、全 $r \ge 3$ で `V2 -> (0,3,0,0,0)`（純 `V` 応手のみ）、さらに $B_{\mathrm{clean}} \setminus \{00000\}$ の全 $r \ge 3$ 左手番を鳩の巣縦棒降下で証明し、全 $\mathcal{F}^*$ の $r \ge 2$ 右手番左必勝・全 $B_{\mathrm{clean}}$ の $r \ge 3$ 両手番 `L`・空 5×5 全 $r \ge 1$ `L` を強帰納確立。[検算](verification/verify_five_empty_pure_level_a.py)・[ログ](results/five-empty-pure-level-a.txt)（0.12s、AST 0 辞書、相違 0）。

### 二相正方形評価・多幅代数・隔離区画階層（`research/two-phase-square-evaluation` 統合・2026-12-14）

`research/two-phase-square-evaluation`（計 109 証明・73 検証）を `main` へ無衝突統合。主要到達点（新規完了・独立検算済み 5 編および既存基盤；統合前ブランチの旧ファイル群は各文書記載の証明水準をそのまま保持し全件再査読は主張しない）：

- **5×5 残数 0・低圧縮 $r=1$ 完全分類**：[5×5 残数0完全評価](proofs/two-phase-five-zero-clear-complete.md)（A）を基盤に、[5×5 低圧縮 179 形 $r=1$ 左手番完全分類](proofs/two-phase-five-low-r1-left-complete.md)（左勝 173・右勝 6、41 分岐）と[右手番・両手番完全分類](proofs/two-phase-five-low-r1-right-complete.md)（即消去算術式 1,253 手＋非即勝 19 代表 128 分岐＋右手番左勝 48 代表反証；全 179 形両手番 **L=77, N=96, P=4, R=2**、不一致 0）を完成。
- **多幅 $A/\uparrow/Z/\text{nimber}$ 自由アーベル群の完全 $O(1)$ 勝敗・半順序代数（A）**：[完全順序代数](proofs/two-phase-multiwidth-A-up-Z-complete-order.md)で全 $(q, j, n, T, k)$（幅 $0<a<1/2$）の厳密 $O(1)$ 勝敗判定・半順序を証明（最小幅 3/4 原子吸収補題・偶数幅普遍 $\mathcal{N}$ 補題；補題 1 全 1,365 集合＋通常手 4,080 手番で不一致 0）。
- **永久隔離区画の共有予算縮約（A＋B）**：[残数 1 一般区画の差分値木合同](proofs/two-phase-budget-one-general-compartment-reduction.md)で任意能動区画に対する厳密合同 $\mathcal{T}_1(X)$・能動＋即消去混合カットモノイド畳み込み・占有数保存商に対する厳密粗さ（8 セル対 9 セル証人等）を証明。さらに[任意共有予算 $r \ge 0$ の階層連鎖木合同と双方向非単調性](proofs/two-phase-arbitrary-budget-compartment-hierarchy.md)で全 $r \ge 0$ の厳密合同 $\mathcal{T}_r(X)$ と $\equiv_1 \not\subseteq \equiv_2$ かつ $\equiv_{\ge 2} \not\subseteq \equiv_1$（4/8/12 セル受動三つ組が同時消去で全 $r \ge 2$ 厳密合同かつ $r=1$ で分離）を証明。仕切りなし物理連結合成は未解決。

## 3. 消去なしの局所理論

**新定理（A）：[3の倍数幅の4資源完全公式・3占有ブロック定理](proofs/square-free-four-resource-multiple-of-three.md)。** 3倍数幅で正資源が高々3固定ブロックにあるなら資源量・列数任意で固定分割の厳密値。非隣接4資源が別4ブロックにある場合、境界横断2ペアの開始剰余が非減少の例外幾何だけ分割破壊可能。例外ではs=min(ペア資源和), t=max, k=max(s,t-max(0,4-s)), G=min(F,3-d-2^(-s)-2^(-k))。分割破壊 iff Σε_i-1<=2^(-s)。268103実行条件全一致（初回検算転記ミス修正済）。

**新定理（A）：[任意資源数・任意幅の配置欠損・全被覆交換・漸近評価](proofs/square-free-packing-defect-and-asymptote.md)。** 任意ハイパーグラフでU=min matching未被覆資源、L=min(未被覆資源-|M|)、Q=matching上界に対しU-ν<=L<=G<=Q<=U、lim G(Na)/N=U(a)。区間では全被覆可能なら個別正資源重みの最大matchingも全被覆可能（空資源辺を借りる交換証明）。b正資源、ν_*最大重みに対しK=b-ν_*、K-Σ2^(-a)<=G<K、和<=1ならfloor(G)=K-1、全正資源増加でKへ収束。任意幅非隣接ラベルの最大重みはマーク辺の剰余下降数で算術化。3倍数幅の固定分割欠損μにF-μ<=G<=F、各固定ブロック1正資源なら全量一様分割 iff μ=0。397097実行条件成功（重複あり、強い候補下界は反例で棄却）。

**新定理（A）：[幅6/9の厳密分割・任意幅整数閾値](proofs/square-free-partition-and-numeric-threshold.md)。** 正方形不能・脱出不能の幅6/9は固定3列分割の厳密値和。任意3倍数幅でも資源ボーナスの最大1個を除く和<=1なら同じ。抽象ハイパーグラフ削除ゲームの数値性・資源1追加の厳密増加かつ1-Lipschitz、任意整数kにG>=k iff 最小右後続r>k。数のbirthdayによる二進比較・二分探索と線形算術の分割上界を導出。17849実行ケース成功（分割上界の等号仮説の反例3を含む）。一般多項式時間性は未証明。

**新定理（A）：[重み付き最大配置による任意幅数値下界](proofs/square-free-weighted-packing.md)。** 任意固定資源グループの総資源A_Cと、辺が触れる正資源グループ数と1のmaxを重みとする最大matching値ν_wに対しG>=Σ(1-2^(-A_C))-ν_w。最大matchingが各正グループを別辺で全被覆しν_w=νなら等号。幅6以上の正資源2列の全位置・全量を共同最大被覆の有無で厳密閉形式化。11498実行ケース成功。

**新定理（A）：[正資源3列の任意幅厳密値](proofs/square-free-three-resource-columns.md)。** 幅9以上・非隣接正資源3列は最大横配置でペア共同被覆かつ第三資源も被覆できる許容ペア集合Eにより厳密値。E空なら3-d-Σ2^(-a)、非空なら2-d-2^(-(a_i+a_j))-2^(-a_k)の許容ペアmin。2ペアなら両端のmin/maxで閉形式。19103実行ケース全成功。3の倍数幅の正資源3列以下は固定3列分割が厳密、4列への一般拡張には既存幅12反例。

**新定理（A）：[差分基底と旧ラダーのスター臨界](proofs/cold-hot-star-critical-closure.md)。** R_J+star+Bは任意の符号付き旧Hラダー和Bに対し常にN。差分P・旧H・starの全符号付き和の非再帰比較を完成。600実行ケース全一致。

**新定理（A）：[正方形不能・脱出不能の任意幅数値定理](proofs/square-free-no-escape-numeric-theorem.md)。** Sが将来も不能でVによる完全満杯列を生じない全幅局面は数値（VとHの交換による証明）。連結幅3〜5では縦資源総数tとH後の最小残存資源kから厳密値k-2^(-(t-2k))。任意幅の最大H配置一横集中族では1-floor(w/3)-2^(-t)。一般幅12の固定3列分割公式には厳密有限反例。870実行ケース（反例3を含む）。

**新定理（A）：[共通数・スター右応答スイッチ列の平行移動](proofs/general-switch-ladder-translation.md)。** 任意二進数k>l、b=0,1、C_0={k|l+b*},C_(j+1)={k,C_j|l+b*}はC_j=C_0+H_(k-l,b,j)。幅3中央2の全厳密値を既存スイッチ・ラダー群へ追加基底なしに変換。670実行等式全一致。

**新定理（A）：[幅2の全高さ厳密値公式と二重ラダー比較](proofs/width-two-all-heights-exact.md)。** 最小高さ9〜17と偶数m>=14・奇数m>=19の全M>=mについて、Q_r, R_(r,j), Z_(r,j)等の厳密Conway値を高さと3剰余の公式で決定。既存m<=8と合わせ全幅2の厳密値。R/Zの全単独値対の比較も閉形式。Zの単調増加仮説は反例で撤回。25676実行条件全成功。

**新定理（A）：[二重ラダーの階層平行移動・差分基底・旧ラダーとの隔離](proofs/width-two-cold-basis-and-separation.md)。** Q_r=r up+[r偶数]star、R/Zの階層移動はr(up+star)の加算。R_0,jの差分P_j={0|star-R_(j-1)}は任意の下位Pおよび旧Hの有限非負和より大きい。Pの全符号付き和・starを辞書式係数で完全比較。旧H混合の非star・非臨界starも閉形式。特殊ZはP+star群に属さない。4024実行条件全成功、臨界84は主張外。

**新定理（A）：[全幅2の厳密係数評価器](proofs/width-two-complete-coefficient-evaluator.md)。** 残るY/Z/V/F型を追加し、全高さの幅2値を数・装飾スイッチ・star・整数原子係数に変換。任意符号付き独立和の等式・全大小比較を係数再帰で厳密評価、重み付きノルムの減少で停止性を証明。616実行条件全成功、大規模な直接Conway展開はタイムアウト。追加原子の係数表示の一意性、一般多項式時間・完全非再帰閉形式は未証明。

**新定理（A）：[任意階層・2色ラダーと単一幅スイッチの完全合成](proofs/multilevel-switch-boundary.md)。** 任意の固定正二進有理数sのスイッチT_sと全階層2色ラダー・star・数値の符号付き和を完全評価する。奇数スイッチ境界はsより小さい最小非零レベルの色別符号、同じsの色1正符号または色0最大正添字除去後の符号で判定。star奇数は下側境界でL。11532厳密比較を実行照合、全一致。

**新定理（A）：[任意幅の装飾スイッチ・周期4無限小・2色ラダーの統合係数代数](proofs/decorated-switch-torsion-algebra.md)。** 装飾スイッチから厳密位数4の無限小D_tを構成（2D_t=star、4D_t=0）、任意幅の純スイッチとD_t・star・全階層2色ラダー・数値の生成群に一意な係数正規形を構築。非零D支持を含む冷たい和は常にN。純スイッチ幅の降順交代和で数比較を包囲し、熱い境界は幅と係数だけの整礎再帰で完全評価。同色同幅の最大添字応答優越で分岐高々4m（mは幅種数）。1236直接比較・2692圧縮前後比較の実行に全一致。大規模直接混合検算はタイムアウト、一般多項式時間性・任意局面の表現可能性は未証明。

**新定理（A）：[幅3の3中心値分解と熱い型の負無限小補正](proofs/width-three-switch-center-decomposition.md)。** 全最小高さ11以上の3列の値は0,1,T={1|0}のいずれかと無限小の和。熱いN型はTより厳密に小さく、熱いL型はTと比較不能。T+T=1による中心の加算・繰り上がり、境界以外の一般混合勝敗を証明。79165条件を実行照合。

**新定理（A）：[中心分解の最小高さ8への拡張・中央9の厳密ラダー・スイッチ付き合成代数](proofs/width-three-switch-ladder-complete.md)。** 中心値分解を全最小高さ8以上に拡張、残差符号も中央9の例外を除いて同じ。G(11,9,u)=T+L_floor((u-11)/3)（u>=11、L_0=0,L_(j+1)={L_j|{0|-1}}）を厳密証明、幅2最小5のラダーと同一。数値・スター・スイッチ・この単一右応答ラダーの任意符号付き和は係数加算・繰り上がり・辞書式符号で境界も含め完全評価。65231実行条件全一致。異色/異レベルの奇数スイッチ境界は未解決。

**新定理（A）：[全幅3の数比較周期4と端最小族の大差飽和](proofs/width-three-all-minimum-period-and-gap-saturation.md)。** 全a,b,c>=8で全二進有理数との比較は同時+4で不変、全負数より大きく全1超の数より小さい。端最小mの剰余1,2の閉式、剰余0の低差・大差g>=18での中心値、剰余3のg>=15での比較不能区間[0,1]を解析証明。167162実行比較条件、g=17の鋭さの有限反例を含む。

**新定理（A）：[全高最小幅3の10元数比較型と定数回算術評価](proofs/width-three-ten-numeric-types.md)。** 全a,b,c>=8において0<x<1との比較が一様。0,1/2,1との比較3文字を10型の算術式で完全分類。数値独立文脈の勝敗同値は10類が最小で、局所評価も数値との合成も高さに依存しない定数個の算術・比較。200代表の1600代数条件および322400直接比較を実行し全一致。任意の非数成分の混合は未解決。

**新定理（A）：[中央最小幅3の全二進有理数比較の周期4定理](proofs/width-three-central-period-four.md)。** a,c>=b>=8で任意二進有理数xとの比較 (<,>,=,∥) は全3列同時+4で不変。中央のmod4、準備V回数、端差のみで全比較を決定。開始点8と最小正周期4は鋭い。境界(m,m+1,u),m≡0 mod4,m>=8の中心値も証明。567315比較を実行照合し全一致、周期前4反例も確認。

**新反例（B）：[数比較周期と完全文脈同値を分離する反例](proofs/width-three-numeric-period-context-counterexample.md)。** G(9,9,9) と G(13,13,13) は全数比較一致だが、C=G(16,16)+G(1,1,1) を加えると前者P、後者L。厳密有限再帰で8条件を実行確認。数比較周期は全Conway値周期ではない。より高い開始点での最終値周期性は否定しない。

**新定理（A）：[中央5〜8の全二進有理数比較](proofs/width-three-central-five-eight-numeric-profile.md)。** a,c>=b、b=5..8。中央5で両端2 mod3なら厳密負二進分数、他の非例外は負無限小、端7の例外は数比較不能区間を算術式で評価。中央6/7の全数比較区間、中央8の0/1/1+正無限小を証明。3572主局面、133834数比較、1067境界条件の実行検算に一致。

**新定理（A、既存定理の算術的帰結）：[任意幅3の両手番勝敗公式と中央最小族の全高さS費用](proofs/width-three-all-central-outcomes.md)。** 任意の正3列は右手番周期4/5公式を高々5左後続に適用すれば両手番勝敗と必勝手を非再帰で決定。最小4以上なら両手番の厳密S費用、中央最小b>=4の全高さ閉形式も得た。32800反転代表局面で135900条件実行照合。単独盤面の結果であり一般合成は未解決。

**新定理（A）：[幅3の低い列の厳密値・無限小包囲・数比較](proofs/width-three-low-columns-exact-and-bounds.md)。** 中央3・両端a,c>=3でG={floor(a/3)+floor(c/3)|{0|-1},G(1,1,a),G(1,1,c)}、中央Vが全左手を優越。端2中央3の厳密値も証明。端1・残り最小4以上は全て負無限小、最小4/5はスターと比較不能、6以上はスター未満。端2・残りb,c>=2の全二進有理数との比較不能区間は厳密に[-1,floor(c/3)]。35427実行照合ケース全成功。後二者は完全値の公式ではない。

**新定理（A）：[中央空き高さ4の全高さ中心値](proofs/width-three-central-four-center.md)。** a,c>=4、t=floor((a-4)/3)+floor((c-4)/3)に対しt=0/1ならG=0/1、t>=2かつmin<=5なら1+正無限小、min>=6かつt=2なら2、min>=6かつt>=3なら2+正無限小。全高さの算術評価と単独勝敗（t=0:P、それ以外L）。27918追加実行照合ケース全成功。無限小の完全値は未解決。

**新定理（A）：[階層別積部分順序による数・スター応答ラダーの完全合成](proofs/multilevel-two-response-product-order.md)。** 全正二進有理数t、両色b=0,1、全添字jのラダーの任意符号付き有限和を、最小非零レベルの2色辞書式積部分順序で厳密比較。符号衝突も下位の任意有限和・差では解消しない。数値部・スター偶奇を含む完全な係数不変量。射影補題との同時帰納が核心。40750条件を実行照合、不一致0。t=0、別の摂動応答、任意連結盤面は別問題。

**新定理（A）：[同一数値レベルの数・スター応答ラダーの積部分順序群](proofs/two-response-ladder-product-order.md)。** 任意の正二進有理数tに対し、c_b={0|-t+b*}（b=0,1）を共通右応答とする2種のラダーの全符号付き有限和は、色別辞書式係数ベクトルの積部分順序群で厳密に評価できる。全符号付き和は*と比較不能。数値部・2係数ベクトル・スター偶奇で値と勝敗を判定。幅2最小5・6の混合、幅3の一部の負無限小による相殺を含む。9848条件を実行照合、不一致0。複数tに両色を許す階層混合は別問題。

**新定理（A）：[異なる数値応答の統合辞書式順序群](proofs/mixed-ladder-lexicographic-group.md)。** 各正二進有理数tに一種類の右応答c_t={0|-t+無限小}を選ぶ。L_(t,j+1)={L_(t,j)|c_t}の任意符号付き有限和を、t昇順・各階層内(sum n_j,-n_1,-n_2,...)の統合辞書式ベクトルで厳密比較。核心は同階層の任意非零差が全下位レベルの有限和を超える隔離定理。整数t・無摂動の3976順序対を実行照合、不一致0。同一tの異種応答は除外。

**新定理（A）：[幅3脱出族の全パラメータ対比較](proofs/width-three-escape-order.md)。** Q_(k,0)={0|-k}, Q_(k,j+1)={0|Q_(k,j)}。k>=0,j>=1の全単独値対の大小・比較不能を深さ差とkの大小で判定。幅3(3(j+1),1,3k+1)=-Q_(k,j)。同一数値レベルの異種応答c={0|-1},b={0|-1+*}の正ラダーは全添字対で比較不能。3136比較・56実現等式の実行照合、不一致0。任意有限和への拡張は未完成。

**新定理（A）：[幅3で実現される無限小の無限階層と辞書式合成](proofs/width-three-infinitesimal-hierarchy.md)。** P_k={0|{0|-k}} の任意の有限整数係数和は最小非零添字の係数符号で評価可能。k<lでは任意nについてnP_l<P_k、より一般に下位ラダーの任意有限和もP_k未満。幅3(6,1,3k+1)=-P_k、幅2(5,10)と幅3(1,1,1)の和=P_1。数値部0に制限しても文脈同値類は無限。406実行照合、不一致0。

**新定理（A）：[共通右応答ラダーの厳密辞書式合成](proofs/common-right-ladder-lexicographic.md)。** c={0|v}（vが負の数で上から抑えられる）を共通右手とするL_j={L_(j-1)|c}の有限和は成分数、次に昇順添字の辞書式順序で厳密比較可能。符号付き和は(sum n_j,-n_1,-n_2,...)を加算し辞書式符号で判定。幅2最小5/6の各族に適用。420実行照合、不一致0。異なるcの混合は未解決。

**新定理（A）：[幅2の中心化無限小の7元評価代数](proofs/width-two-centered-seven-element-algebra.md)。** m=8,10以上の全幅2区間、m<=2、m=5,6、m=7の一剰余類と数値区間について、値を数値部＋7元残差に分け加算・有限モノイドで勝敗を厳密評価する。m=5,6,11の例外正無限小は任意個の和でもスターより大きくならず、通常弱正成分と区別が必要。限定文脈の7類最小性。3371局所、171通常二項和、429例外等式、363混合和、343結合律、21識別を実行照合。4項大規模展開はタイムアウト。熱い族・負無限小族・対象外後続手は別問題。

**新定理（A）：[幅2の任意高さに対する無限小包囲と整数比較](proofs/width-two-universal-infinitesimal.md)。** 最小高さm>=5で任意の正二進有理数eに対しG<1+e、m>=10で1-e<G<1+e。m>=18では常に1+正無限小で閾値18は最小。m>=8の整数1との比較を全高さで完全分類。限定された独立和で区間数と正成分有無の加算・論理和評価が可能。新規40,199条件、旧2,031条件の実行検算は全て一致。厳密な無限小値の一般公式は未解決。

**新定理（A）：[幅2・最小空き高さ6〜8の厳密値](proofs/width-two-minimum-six-eight-exact.md)。** G(6,M)=E_(floor(M/3)−2)、E_0=1、E_(j+1)={E_j|{1|*}}。最小7は剰余類別U/T型、最小8は1+U_floor((M−8)/3)。最小6・8はL、最小7はN。E_j−1はj>=1で正の無限小。882局面・79順序・312上界の実行検算、不一致0。

**新定理（A）：[幅2・最小空き高さ5の厳密値](proofs/width-two-minimum-five-exact.md)。** G(5,M)=D_floor((M-4)/3)、D_0=0、D_(j+1)={D_j|{1|0}}。D_1=1、j>=2は厳密増加する1+正無限小。二進有理数値とこの族の独立和の勝敗を数値部と無限小の有無で判定できる。296局面・98順序・364上界の独立検算、不一致0。

**新定理（A）：[幅2・3の低い列の完全ゲーム値公式](proofs/width-two-three-low-exact-values.md)。** 幅2の最小空き高さ0〜4、幅3の端1で残り2列の最小値2/3、および中央高さ2の全族を任意高さで厳密に評価。共通右オプションqを持つ準備回数型C_j(k,q)の厳密単調性と優越を証明し、中央2は整数対(k,j)のみで値W_j(k)を与える。任意の独立和に置換可能なConway等式。実行済み独立検算4,198局面、不一致0。全幅3と全体の和の高速比較は未完成。


**新定理（A）：[幅3・正方形不能局面の厳密ゲーム値](proofs/width-three-no-square-game-values.md)。** 共有消去残数0。正の3列でSが不可能なら、t=床関数によるV総数、p=3の倍数列の最短脱出数として、脱出不可なら−2^(-t)、脱出可ならT_(p−1)(t−p)（T_0(k)={k|0}、T_(j+1)(k)={T_j(k)|0}）。Conway値の完全等式と局所左手の優越を証明。幅3以下の独立和は任意の二進有理数を実現し、文脈同値類が無限個となるため固定有限ラベルの完全評価は不可能。3,659局面の値等式・3,840順序条件を独立検算、不一致0。任意の幅3局面および固定nでの到達可能性は未証明。


**新定理（A）：[幅2以下の独立和の5元評価代数](proofs/width-two-evaluation-monoid.md)。** 非不偏・r=0、任意高さ・任意個の幅1/2区間。各区間の最小・最大高さから5ラベルを定数個の比較で決定し、固定可換結合演算で全体の勝敗と必勝手を求められる。この限定文脈で5同値類は最小。任意Conwayゲームとの同値ではない。単独1326局面・独立和9976組の検算で不一致0。

すべて空き高さベクトル。F_R(x) は右手番で左が勝つための最小最悪S使用数、F_L(x) は左手番での値。勝てない場合は∞。これらはゲーム値そのものではない。

| テーマ | 主結果と入口 |
|---|---|
| 幅2 | [空盤面の分類](proofs/width-two-no-clear.md)、[合同応手と予備V/Sの共有](proofs/width-two-pooled-responses.md) |
| 幅3 | [mod4・mod5の厳密F_R分類](proofs/width-three-mod4-exact.md)、[予備手1回の保証](proofs/width-three-one-reserve.md) |
| 幅4 | [高さ障壁6](proofs/width-four-barrier.md)、[最小2](proofs/width-four-minimum-two.md)、[最小3](proofs/width-four-minimum-three.md)、[隣接(4,4)対](proofs/width-four-adjacent-four-pair.md)、[内部1](proofs/width-four-interior-one.md)、[端1](proofs/width-four-end-one-congruence.md) |
| 幅4の未解決族 | [一様高さ周期5予想](research-notes/2026-12-11-width-four-uniform-period5-conjecture.md)、[最小4の対称族](research-notes/width-four-minimum-four-symmetric-family.md)、[周期4下界](proofs/width-four-period-four-lower-bound.md) |
| 幅5 | [全高さ分類（B）](proofs/width-five-classification.md)、[高さ障壁7（B）](proofs/capped-height-barrier.md)、[高さ7のS必要数1（B）](proofs/width-five-h7-one-square.md) |
| 幅2/3・空き高さ0〜6 | [左手番の右必勝条件と合成](proofs/square-six-local-right-second-classification.md) |
| 独立成分・保護列 | [幅による帰着](proofs/local-width-reduction.md)、[予備手](proofs/seven-direct-patterns.md)、[S予算付き修正版](proofs/protected-column-square-budget-correction.md)、[幅4と幅2のゲーム値の和](proofs/seven-four-column-sum.md) |

幅4の高さ4の対が距離1または2なら F_R=1（[距離2の直接証明](proofs/width-four-distance-two-four-pair.md)）。幅3の合同公式は右手番・独立した正の3列・外部予備Vなしの条件付き。F値の一般合成法は未完成。保護列の t>q はS無制限の場合の勝利条件であり、S=0保証としては使用しない。

## 4. 消去ありの局所・長方形

- 幅2、高さ4以上、r>=1で非不偏L：[証明](proofs/width-two.md)。
- 4×3はr=0で両ルールN、r>=1で不偏P・非不偏R：[証明](proofs/rectangle-four-by-three.md)。
- 5×3非不偏は全rでL：[直接証明](proofs/width-five-rectangles-analytic.md)。
- 幅5・全高さの分類は有限状態証明を含む：[分類](proofs/width-five-classification.md)。
- 5×3の中間局面の周期2：[証明](proofs/period-two-5x3.md)。
- 7×7のS使用上限3、消去中Vのみの制約付き戦略：[証明書](proofs/seven-three-squares.md)、[手数上界](proofs/seven-progress.md)、[高残数直接リセット](proofs/seven-two-rounds.md)。消去なしの2・3・2の上界は[修復済み左先手](proofs/seven-v2-repaired-upper-bound.md)と[右先手](proofs/seven-right-first-upper3.md)の有限証明書。数値は空盤面左先手2、右先手3、第2列V後右手番2。

## 5. 監査・参照方針

- 全rの主張を確認する際は本一覧の正本を優先。旧研究ノートは過程として保存。
- 証明書の合法手網羅性、停止条件、閉包、初期条件、残数境界、順位減少の全項目を確認する。
- [4×4旧証明書監査](research-notes/2026-12-11-square-four-certificate-audit.md)、[7×7のS予算監査](research-notes/2026-12-11-upper-bound-audit.md)と[修正定理](proofs/protected-column-square-budget-correction.md)を参照。
- 本整理では各大規模証明書を再実行していない。各文書の検算報告を参照し、第三者査読済みとは扱わない。
- 旧READMEの定理・実験・進捗の原文は[整理前固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/README.md)。

幅4の両端高さ4では [一様上界2と部分厳密分類](proofs/width-four-end-four-pair.md)：内側最小値が8未満または3 mod 5でなければ厳密に1。例外類の下界2は未証明。
