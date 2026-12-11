> **2026-12-11 7×7非不偏・全有限rの明示戦略証明**：全r≥0でL。正残数395条件・残数0の23,263行を明示し、保護列の予備手定理と整礎帰納法で閉じた。保存済み表を独立セル実装で再取得照合し、正残数5,261後続条件・残数0の61,724着手条件・12初期条件で不一致0。勝敗の後退計算は候補発見にのみ使用。大規模有限表のため純構造的圧縮は未完成。[証明](proofs/seven-all-clears-direct-strategy.md)。

> **2026-12-11 6×6の終盤を局所分類で圧縮**：消去なし・空き高さ0〜6の幅2/3について、左手番からの右必勝条件を完全に直接証明。境界の高さ1以下を使う合成定理も追加。元の戦略を変更せず新しい停止条件を適用し、8,704→5,007表行、9,740→5,892手番残数条件へ削減。幅2/3の392件の独立検算および保存後の圧縮表の全遷移閉包照合で不一致0。高残数の構造的圧縮は未完成。[局所分類](proofs/square-six-local-right-second-classification.md)・[圧縮表](proofs/square-six-all-clears-local-compression-table.md)。

> **2026-12-11 6×6非不偏・全有限rの明示戦略証明書**：N (r=0)、R (r≥1)。残数3以上を共通戦略型とし、残数0〜2への境界を閉じる。8,704表行・9,740手番残数条件（高残数1,678）、23,353着手・28,701遷移条件を保存前後の別実装で確認、不一致0。証明の論理は具体的応手の閉包と整礎帰納法であり、勝敗再帰の値を仮定しない。ただし大規模な有限証明書であり、少数の数学的補題による純解析的圧縮は未完成。[証明書](proofs/square-six-all-clears-direct-strategy.md)。

> **6×6非不偏・表なしの幾何学的部分定理**：左の消去なしSには同じSを重ねることで盤面の占有高さを増やさず1消去。空列VにはHを重ね、明示的な局所高さ更新へ帰着。最後の消去後、全空き高さ4〜6かつ隣接(6,6)がなければ、三列ずつの不変量で右必勝を直接証明。空盤面からこの終盤族への強制は未証明。[証明](proofs/square-six-positive-clear-geometric-reduction.md)。

> **2026-12-11 4×4非不偏・全有限rの明示戦略による直接帰納証明**：L (r=0〜3)、P (r=4〜7)、R (r≥8)。残数9以上を共通戦略型にまとめ、8以下の境界へ接続。390行（展開887条件、高残数59局面）、1,673着手・1,742遷移型を勝敗再帰なしの独立実装で照合し、保存後の表も再読込して不一致0。証明は明示戦略・閉包性・整礎帰納法に基づき、5×5と同じ形式。戦略発見と検算には計算機使用。短い一般公式への圧縮と第三者査読は未実施。[証明](proofs/square-four-all-clears-direct-strategy.md)。

> **6×6非不偏 r=1 の構成的証明**：消去前3形、消去後58形、局所応手59形を明示し、区間分割補題と整礎帰納法で両先手の右必勝を示した。全局面の勝敗表は証明に用いない。有限応手表を残すため短い構造的証明・全rの直接証明は未完成。[証明](proofs/square-six-one-clear-constructive.md)。

> **2026-12-11 5×5非不偏・全有限rの明示戦略による数学的帰納証明**：高残数r≥4では14コンパクト形（反転を除く）の不変集合に閉じ、毎往復1〜2消去。境界r=2,3以下を追加57行の局所応手で閉じる。初手左V1・右空盤面。既存r=1〜4の直接証明も含め640応手、境界を含む768照合、r=1開局14枝で不一致0。勝敗表やminimax値を前提にしない明示的有限場合分けと整礎帰納によってr=0はR、全有限r≥1はL。候補発見・検算は計算機使用、より短い一様な数式規則への圧縮は別課題。[証明](proofs/square-five-all-clears-direct-strategy.md)。

> **2026-12-11 低いコンパクト盤面のリセット定理（直接証明）**：幅4以上・高さ5以上で、占有高さ2以下の安定コンパクト右手番から、右の全着手に対し左が1手応じて同じ高さ2以下の集合へ戻せる。1往復1〜4消去、幅5では最大3。5×5の帰納基底を99反転類×3層に縮約。計算上r=5,6,7の99類は全て左必勝だが、基底の純解析証明は未完成。179盤面・1,253枝で局所応手を独立検算、不一致0。[証明](proofs/low-compact-reset-height-two.md)。

> **2026-12-11 5×5非不偏・r=2,3,4の明示応手証明**：r=1の終盤補題を再利用し、追加31局面・197応手を記載。合法手集合・消去処理・遷移先・停止条件への閉包を別実装で照合し不一致0。全状態の勝敗表は証明に不要。[証明](proofs/square-five-two-to-four-clears-partizan.md)。また高さ5以上の任意幅（幅2以上）で、安定コンパクト右手番から左が1往復で1〜4回消去して安定コンパクト右手番へ戻す直接補題を証明（r≥5）。全rへの帰納には基底局面族の証明がなお必要。[構造定理](proofs/width-five-positive-budget-structure.md)。

> **2026-12-11 任意幅の解析的共通定理・6×6消去なしの直接証明**：コンパクト消去写像の冪等性から最大2消去を全幅・高さで証明（既存の幅5補題を統合）。安定状態の反転類は4/5/6/7幅で91/328/1090/3730。幅3以上・高さ4以上で右の高々3手の消去強制を共通証明。6×6非不偏r=0は中央S3・H2による明示応手（19+37形）でNを構成的に証明。正のrの純解析的勝敗証明は継続。[共通定理](proofs/general-compact-clear-structure.md)・[消去なし直接証明](proofs/square-six-no-clear-constructive.md)。

> **2026-12-11 5×5非不偏・r=1を計算機なしで検証可能な直接証明へ**：両先手とも開局で消去を使い切り、5種類の空き高さ形33535・35355・44335・51545・54455へ帰着。幅2/3の予備V・独立成分補題と15形53枝の明示応手を座標和の帰納法で閉じ、Lを証明。[証明](proofs/square-five-one-clear-partizan.md)。候補発見には計算を使用したが証明は応手と規則から直接確認可能。r≥2は継続課題。また最大2消去補題の旧証明にあったコンパクト仮定を修正し、任意幅・高さへの一般化と安定状態数の漸化式を追加した。[構造定理](proofs/width-five-positive-budget-structure.md)。

> **2026-12-11 5×5正の消去予算の構造定理**：安定コンパクト盤面は列高さベクトル619個（左右反転328類）に厳密に帰着。1手の連鎖消去は最大2回。右は安定状態から高々3手で消去または左の着手不能を強制する。いずれも高さ5のゲーム規則からの直接証明で、全状態探索に依存しない。4×4の91類・二層帰納と同じ核を5×5へ拡張。[証明](proofs/width-five-positive-budget-structure.md)。空盤面の全r≥1を手計算の局所補題だけで閉じる課題は継続。

> **2026-12-11 6×6非不偏・全有限rの空盤面分類**

> **2026-12-11 6×6非不偏の解析的補題**：任意幅2以上・高さ5以上の安定コンパクト局面から、右は高さ最大列を含む正方形Sを使い、左の応手後も高々もう1回のSで縦消去を強制できる。左手番なら左の1手の後、消去がなければ右のS一手で消去。これは全状態列挙を使わない局所定理だが、消去後の手番・形状を制御する勝敗証明は未完成。[証明](proofs/square-six-analytic-clear-forcing.md)。：r=0はN、r≥1はR。到達可能22,236状態・173,812遷移を構成し、1手最大2消去、全状態ベクトルW5=W6=W7=0、右手番終端なしから無限尾部を固定点で閉じた。4×4・5×5と同じ有限状態消去予算帰納法に適合。[証明](proofs/square-six-nonimpartial-classification.md)・[検証器](verification/width_six_square_nonimpartial.py)・[実行ログ](results/square-six-nonimpartial-verification.txt)。

> **2026-12-11** 端列1の対称族 W_n=F_R(1,n,n,n) を解析的に確定：n≡1,2 (mod 4) または n=3 は∞、それ以外は floor((n+1)/4)。幅3の合同族A_k (k≥1), B_k (k≥0) も端列1へ拡張。JavaScript独立再帰で789族局面と40対称局面を照合し不一致0。Python再現コードは追加済みだが未実行。端列1の一般分類は同証明の末節で解決済み。B/C補助族は未解決。[証明](proofs/width-four-end-one-congruence.md)。

> **2026-12-11 5×4非不偏・r≥8の右必勝戦略**：右手番750高さベクトルのうち743が右必勝、7が左必勝。右は原則H2、18例外だけH1/H3等に変える高さ規則で不変集合を維持。高残数1,149盤面、低残数境界1,450状態、有限閉包は右5,668・左2,089状態。空盤面の全r≥8で右必勝を構成的に証明。[研究ノート](research-notes/2026-12-11-width-five-by-four-positive-clear.md)・[検証器](verification/width_five_by_four_nonimpartial_hybrid.py)。

> **2026-12-11 5×5不偏・消去上限の最小周期930**：空盤面の勝敗列はr=337から最小周期930（1周期N=505、P=425）。全3,993到達可能安定盤面の勝敗表もr=365から最小周期930。r=5はP。直前2枚で決まる有限状態漸化式と周期一致証明書で確認。[証明](proofs/impartial-five-by-five-period-930.md)・[検証コード](verification/impartial_5x5_period.py)。

> **2026-12-11 5×5非不偏・全有限r≥1のハイブリッド戦略証明書**：初期r≤9は低残数閉包（右620状態・左3,807応手）で処理。r≥10は高さだけで選ぶ左の必勝手と高残数閉包（左1,133盤面・右384盤面）で進み、境界1,474状態を低残数証明書へ接続。全有限r≥1の構成的コンピュータ援用証明が完成。低残数応手の純解析的圧縮は未完成。[研究ノート](research-notes/2026-12-11-width-five-positive-clear-reduction.md)・[検証器](verification/width_five_h5_hybrid_all_budgets.py)。

> **幅4証明監査（2026-12-11）**：左端(4,4)対の旧応手V2は k=8 で追加S2を要するため誤り。k≥7ではV3で同族の小さい局面へ帰着する強い帰納法に修正し、結論S1を維持。対称族(4,n,n,n)のS2/S3即時封鎖と端列1への幅3公式適用は撤回。周期予想は未証明。[修正証明](proofs/width-four-minimum-four-left-pair.md)・[対称族ノート](research-notes/width-four-minimum-four-symmetric-family.md)。

> **2026-12-11 5×5非不偏・高消去残数の高さベクトル定理**：左手番ではr≥6の勝敗が内部の穴に依存せず、762種類の到達可能高さベクトルのうち756が左必勝、6が右必勝。750個の低列を含む勝ち形には高さだけで選べるV規則、残る4形にはS1/S4の規則を得た。1手最大2消去とr=6,7,8表の一致で全r≥6へ拡張。[研究ノート](research-notes/2026-12-11-width-five-positive-clear-reduction.md)・[検証コード](verification/width_five_h5_strategy_reduction.py)。

> **2026-12-11 5×5正の消去上限の解析的帰着**：左先手の中央V3と両先手の初手応手表により、5×5非不偏ゲームを11残余形へ帰着。残数0〜8の有限戦略閉包は296右手番状態・1,267左応手で検証。これは初期帰着と有限証明書であり、残余核を少数の一般補題に圧縮する純解析的証明は未完成。[研究ノート](research-notes/2026-12-11-width-five-positive-clear-reduction.md)・[検証コード](verification/width_five_h5_strategy_reduction.py)。

> **2026-12-11 4×4全r分類を完全証明**：非不偏はL（r=0〜3）、P（r=4〜7）、R（r≥8）。不偏はN（r=0〜5）、P（r=6〜28）、r≥14で最小周期33。91安定状態の固定Boolean帰納式をゲーム規則から独立生成し、r=0,1の基底値も規則から独立再計算（r=0は高さベクトル、r=1は占有マスク）。全掲載ベクトル一致と無限尾部の帰納閉包を検証。[完全証明](proofs/square-four-full-r-classification.md)・[規則由来検証器](verification/verify_square_four_rule_derived_recurrence.py)。

> **2026-12-11 幅5の解析的証明**：5×3非不偏は全有限rでL（消去残数の帰納法）、5×3不偏はr=0でN、5×5非不偏はr=0でR（13種類の局所応手と強い帰納法）。正のrの5×5の純解析証明は未完成。[証明](proofs/width-five-rectangles-analytic.md)。

> **2026-12-11 4×3長方形盤面の完全分類（解析的証明）**：不偏・非不偏とも r=0 はN。r≥1は不偏P、非不偏R。全有限rを局所応手と帰納法で証明。[証明](proofs/rectangle-four-by-three.md)。

> **2026-12-11 正方形盤面の証明状況**：3×3は両ルール・全r、4×4も両ルール・全有限rの空盤面勝敗分類を証明済み。[4×4完全証明](proofs/square-four-full-r-classification.md)・[全体進捗](proofs/square-board-3x3-4x4.md)。

> **2026-12-11 幅4・隣接する(4,4)対の完全分類**：全列4以上で隣接する2列がともに4なら、右手番の必要S数は厳密に1。左端・中央・右端の3位置すべてを高さ上限なしで証明。Python独立再帰4,107チェック一致。[統合定理](proofs/width-four-adjacent-four-pair.md)・[検算](verification/verify_width_four_adjacent_four_pair.py)。


> **2026-12-11 幅4・左端対(4,4)の完全証明**：任意の \(c,d\ge4\) で右手番値 \(F_R(4,4,c,d)=1\)。右の全5初手を場合分けし、幅4基本形IIと幅2予備手定理に帰着。Sなしの下界も直接証明。Python独立再帰で1,369状態を検算。[証明](proofs/width-four-minimum-four-left-pair.md)・[検算](verification/verify_width_four_minimum_four_left_pair.py)。


> **幅4一様高さの新予想（未証明）**：右手番・消去なしで \(F_R(h,h,h,h)=1\) if \(h\equiv0,4\pmod5\)、otherwise 2。高さ4〜50の47値で有限minimaxと一致。数学的証明は未完成。[研究ノート](research-notes/2026-12-11-width-four-uniform-period5-conjecture.md)・[再現コード](verification/discover_width_four_uniform_period5.py)。


> **2026-12-11 幅4の追加結果**：中央2列がともに4の局面(a,4,4,d)は、右手番でS高々1回により左必勝。幅2の合同応手定理に帰着する直接証明。高さ4〜40の1,369状態を有限再帰で検算。[証明](proofs/width-four-minimum-four-shared-pair.md)・[研究ノート](research-notes/2026-12-11-width-four-followup.md)。


# 消去ありブロック落としゲームの組合せゲーム理論的研究

> **2026-12-11 幅4の最小高さ2・3を完全分類**：正の4列・右手番・消去なしで、最小高さ2なら右必勝。最小高さ3なら左がSを高々1回で勝つ唯一の形は中央2列が3で、端の最大が6以上の場合。それ以外は右必勝。高さ上限なしの直接証明。Python独立再帰で合計46,800状態を検算し不一致0。7×7証明書は364状態へ縮小。[最小2](proofs/width-four-minimum-two.md)・[最小3](proofs/width-four-minimum-three.md)・[研究ノート](research-notes/2026-12-11-width-four-low-minima.md)。


> **2026-12-11 幅3の完全分類**：消去なし・右手番・正の独立3列で、予備Vなしの勝敗と必要S数を最小高さmod4と隣接最小値差mod5で完全に証明。さらに最小高さ3/4の予備V1・S1保証を証明。7×7固定表は378状態へ縮小。[完全分類](proofs/width-three-mod4-exact.md)・[予備手定理](proofs/width-three-one-reserve.md)・[進捗](research-notes/2026-12-11-width-three-exact.md)。


> **2026-12-11 局所戦略の構造化**：幅3直接規則、幅を順位とする1往復分解、幅2合同応手、幅4のS予算付き直接形を証明。旧幅4障壁の中央S後の手番も修正。右先手の固定応手表は855→379状態、4462→2469応手に縮小し、保存済み証明書を独立照合した。序盤からの完全な直接戦略は未完成。[研究ノート](research-notes/2026-12-11-local-width-structural.md)・[構造化証明書](verification/seven_right_first_upper3_structural_certificate.json)。


> **2026-12-11 構造化の進展**：低いコアの右単独手数の厳密公式と、幅2区間の最小高さmod 5による局所応手定理を解析的に証明。既存の右先手上界3証明書の16状態を直接規則に置換し、855→839非終端状態、4462→4446応手に縮小した。短い序盤・中盤戦略は未完成。[証明](proofs/low-core-capacity-and-width-two-response.md)・[研究ノート](research-notes/2026-12-11-low-core-mod5.md)。


> **2026-12-11 右先手の上界3も有限戦略で証明**：修正したポテンシャル定理と修復済みV2証明を終端条件として、855非終端状態・4462応手の明示的な証明書を構成。全2937到達状態を独立照合済み。全8^7の後退解析を検証に用いない。これで2・3・2の有限戦略による上下界が揃った。なお候補発見には局所探索を使用しており、短い純解析的な着手規則の証明は未完成。[上界証明](proofs/seven-right-first-upper3.md)・[検証器](verification/verify_seven_right_first_upper3.py)。


> **2026-12-11 修復完了（有限証明）**：旧終端条件の誤用を修正し、217状態・720応手のVのみ補足証明書を追加。到達する旧Bの6件は費用1として再計算した。第2列V後の全11応手の接続と費用2以下を独立検査で確認し、空盤面左先手の上界2も復旧した。右先手の上界3の短い構造証明は引き続き未完成。[修復証明](proofs/seven-v2-repaired-upper-bound.md)・[検証器](verification/verify_seven_v2_repaired.py)。


> **2026-12-11 監査による重要な訂正**：旧保護列定理の t>q は通常の必勝性であり、追加Sなしを保証しない。上界証明書8個のB終端486行の局所照合で13行が失敗したため、第2列V後と空盤面左先手の有限上界2は修正待ちに戻す。数値2・3・2は既存の厳密後退解析による結果として維持する。詳細：[監査](research-notes/2026-12-11-upper-bound-audit.md)、[修正した解析的定理](proofs/protected-column-square-budget-correction.md)。


縦長・横長・正方形のブロックを交互に落とし、一定長以上の連続マスを消去する有限二人零和完全情報ゲームを研究する。盤面サイズ、共有消去上限、使用可能なブロックの非対称性と勝敗の関係を扱う。

## 7×7非不偏ゲームの現状（2026年12月10日）

**空の7×7盤面は結果類 L。** 初期消去上限が任意の非負整数で、左・右のどちらが先に打っても左が勝つ。左が先に打つ場合は、左から2列目の縦長 V が共通の必勝初手になる。

| 条件 | 左の着手方法 |
| --- | --- |
| 右の着手前に消去残数が7以上 | 右の手で消去が起きなければ着手前に右のブロックが覆う列のうち最も高い列に V。消去が起きれば消去後の非空列に V（空盤面なら任意の列）。 |
| 右の着手前に消去残数が1〜6 | 2往復の安全性判定で、必勝条件を保つ V を選ぶ。右の手で最後の消去が起きた場合は終盤の計算に移る。 |
| 消去残数が0 | 各列の上の空き高さから、左が勝つために必要な正方形 S の最小最悪使用回数を漸化式で計算する。この戦略では最大3個で足りる。 |

- **証明と再現。** 帰納法と有限検証を組み合わせた証明。7,312盤面と残数の5分類を組み合わせた全36,560候補について、絞り込みの2回目と3回目の集合が一致することと、両開始条件の所属を検証した。応手は保存済みの盤面表を引かず、漸化式と安全性判定で計算できる。[証明](proofs/seven-two-rounds.md)・[検証コード](verification/seven_two_rounds.cpp)・[実行結果](results/seven-two-rounds.md)
- **手計算で説明できる範囲。** 幅2（高さ4以上、初期消去上限1以上）では消去を使うタイミングと手数の偶奇から必勝戦略を証明できる。7×7の一部にも、消去後に空き高さ0の列で盤面が分かれることを利用した解析的証明がある。7×7の残数1〜6から消去終了後までを短い手計算規則で一貫して打てるようにすることは引き続き研究中。[幅2の証明](proofs/width-two.md)・[7×7の独立区間の合成](proofs/seven-four-column-sum.md)
- **対戦デモと資料。** ローカルの7×7デモでは、左CPUが上の必勝戦略で着手する。右CPUは消去が残る局面で制限付き探索を使う。第11回の個人課題用PDFではルール・数学的性質・証明を整理し、第14回の発表用スライドには証明の概要とデモ手順を載せた。

## 解析的な主結果

- **幅2・消去あり**：高さ \(h\ge4\)、消去上限 \(r\ge1\) の非不偏ゲームでは、左は先手・後手のどちらでも必勝。
- **幅2・消去なし**：全高さ \(h\ge1\) の空盤面分類を幅2の補足証明に整理。
- **幅4・消去なし**：全列の残り空き高さが6以上なら、両手番とも左必勝（高さ障壁 \(M_4=6\)）。
- **幅4・消去なしの低い最小高さ**：最小高さ2は右必勝、最小高さ3は中央2列が3かつ端の最大が6以上の場合だけ左がS1回で勝つ。両者とも任意高さで直接証明。
- **一般幅リセット定理**：幅 \(w\) の消去なし高さ障壁 \(M_w\) が証明できれば、高さ \(h\ge\max(6,M_w+4)\) で全消去上限 \(r\ge0\) に拡張できる。
- **状態レベルの周期2**：幅5・高さ3の到達可能局面Aは、残り消去回数について最小周期2を持つ。元資料の到達手順の誤記を修正し、全状態表の周期を検証コードで確認した。

## 計算機援用による新定理

- **幅5の最小高さ障壁は $M_5=7$**。消去なしで全列の空き高さ7以上なら両手番とも左必勝。有限抽象化と整礎帰納法による無限範囲の証明であり、有限高さだけの探索ではない。一般幅リセット定理から幅5・高さ11以上の空盤面では全消去上限で左必勝。
- [証明](proofs/capped-height-barrier.md)・[実行ログ](results/capped-height-barrier.md)・[C++実装](verification/capped_height_barrier.cpp)。

- **幅5・高さ7・消去なしの右先手値は1**：C=17・D=11・B=42状態の応手証明書で上界、13状態の右必勝閉集合で下界を証明。全8^5状態の後退解析を証明には使用しない。[証明](proofs/width-five-h7-one-square.md)・[検証コード](verification/width_five_h7_one_square.py)。

- **幅5・非不偏の完全分類（全高さ・全消去上限）**：高さ7以上は常にL、高さ6は消去なしN・消去ありL。高さ1〜5も完全分類した。[分類と計算機援用証明](proofs/width-five-classification.md)・[Python再現コード](verification/width_five_classification.py)。

- **7×7・非不偏：任意の消去上限で左必勝**。安定盤面7312個から閉包6477個を構成。正の消去上限なら左の13通りの初手すべてが閉包に入る。応手の約99.97%は縦長で実現できる（構成した不変集合上の統計）。[証明](proofs/seven-square-all-budgets.md)・[C++検証](verification/seven_square_certificate.cpp)・[応手分析](proofs/seven-square-strategy-analysis.md)。


- **7×7消去なし・空盤面右先手の正方形必要数は3（下界を有限証明）**：右の初手を中央H(3,4,5)に固定し、左右反転で正規化した224状態・505応手の有限戦略証明書により $F_R\ge3$ を証明。全 $8^7$ 状態の後退解析は証明に使わない。既存の厳密後退解析による上界3と合わせ、計算機援用の厳密値は $F_R=3$。[証明](proofs/empty-board-right-first-lower-bound-3.md)・[検証コード](verification/empty_board_fr3_lower_bound.py)。
- **空盤面・右先手の上界3：初手11枝の候補応手を整理**：後退解析から各初手への候補V応手を抽出し、左右反転で6代表に整理。これは探索候補であり、上界の構成的証明ではない。次は残り必要S数1・2の枝を既存補題へ帰着し、残り3の枝の共通構造を探す。[研究ノート](research-notes/empty-board-fr3-upper-search.md)。

- **7×7消去なし・空盤面左先手の正方形必要数は2（下界を有限証明）**：左の初手13通りを左右反転で5クラスに整理し、4クラスを既存の第2列V後下界へ、残り4状態を103状態・205応手の有限証明書へ帰着。全 $8^7$ 状態の後退解析は下界証明に使わない。左の初手V(2)で第2列V後の $F_R=2$ に帰着できるため、上界も有限戦略証明済み。したがって $F_L=2$。[証明](proofs/empty-board-left-first-lower-bound-2.md)・[検証コード](verification/empty_board_fl2_lower_bound.py)。

- **7×7消去なし・第2列V後の正方形必要数は2**：下界 $F_R\ge2$ は幅5・幅4の応手表と16局面の閉集合で証明し、上界 $F_R\le2$ は11応手すべての有限戦略証明書で閉じた。したがって $F_R(7,4,7,7,7,7,7)=2$。[下界](proofs/seven-v2-lower-bound.md)・[上界の11枝](research-notes/no-clear-2-3-2-analytic.md)。

- **7×7・第2列V後の正方形上界2：11枝すべてを解析的に閉じた**：右のS(1,2)〜S(6,7)とH(1,2,3)〜H(5,6,7)の11応手を、有限戦略・幅5定理・保護列予備手定理に帰着。最後のS(6,7)枝はC=13・N=14・B=89状態、H(4,5,6)枝はC=20・N=19・B=83状態の有限証明書で処理。これにより下界と合わせて、第2列V後の右手番値 $F_R=2$ が解析的に確定。[3枝](proofs/seven-v2-upper-bound-partial.md)・[H(1,2,3)枝](proofs/seven-v2-h123-one-square.md)・[S(3,4)/S(4,5)枝](proofs/seven-v2-s34-s45-two-square.md)・[H(3,4,5)枝](proofs/seven-v2-h35-two-square.md)・[S(5,6)枝](proofs/seven-v2-s56-two-square.md)・[S(6,7)枝](proofs/seven-v2-s67-two-square.md)・[H(5,6,7)枝](proofs/seven-v2-h57-two-square.md)・[H(4,5,6)枝](proofs/seven-v2-h456-two-square.md)・[検証コード](verification/seven_v2_h456_two_square.py)。

- **7×7の最適正方形上限は3（全有限消去上限・両先手）**。消去中はVのみで進め、右手番に渡す盤面を7マス以下・非空列4以下に抑え、消去終了後にSを最大3個使えば必勝。左から2列目または右から2列目のVが共通初手。[証明](proofs/seven-three-squares.md)・[検証コード](verification/seven_three_squares.cpp)・[実行結果](results/seven-three-squares.md)。

- **7×7の消去進行と手数上界**：左先手・正の消去上限と右先手・上限2以上では毎往復で消去を進め、消去後12手以内に勝てる。右先手・上限1では空往復1以下、消去後11手以内。正方形3個以下も同時保証。[証明](proofs/seven-progress.md)・[検証](verification/seven_progress_certificate.cpp)・[ログ](results/seven-progress.md)。
- **7×7の応手証明書を左右反転で圧縮**：決定的な証明書ベースの方針で到達する状態は2,134組・盤面形状703種類。集計値だけでは応手列を決められない反例も確認。短い人間向け規則は引き続き未解決。[分析](proofs/seven-policy-simplification.md)・[検証コード](verification/seven_policy_compression.cpp)・[実行結果](results/seven-policy-compression.md)。

- **7×7の必勝形状を314種類に削減（鏡像同一視）**：1736状態・19096条件を直接再検証。正方形を最大3個に制限して全初期条件に対応する固定許可位置は最低5種類、縦長はどの列も永久禁止できない。[証明](proofs/seven-shape-reduction.md)・[検証](verification/seven_shape_certificate.cpp)・[形状データ](results/seven-314-shapes.txt)。

- **7×7の2往復安全性規則**：消去中の7マス制限を外すとP_2=P_3。残数4以上なら安定コンパクト盤面7312個すべてで左必勝（消去中Vのみ、終了後S最大3個）。残数7以上では着地支持列へのV等の直接応手で1〜3回消去できる。[証明](proofs/seven-two-rounds.md)・[検証](verification/seven_two_rounds.cpp)・[実行結果](results/seven-two-rounds.md)。

- **7×7消去なしの予備手定理**：孤立列に合計2回以上の縦長を置けるなら両手番で左必勝（全179787ベクトルで検証）。全正の連続区間が幅2以下なら予備手1回で十分（偶奇による手計算証明）。必要予備手数の厳密再帰も構成。[証明](proofs/seven-reserve.md)・[検証](verification/seven_reserve.cpp)。

- **消去なしの純解析的な予備手2回則と封鎖パターン**：相手が届かない保護列に縦長2回分を確保し、温存して他の任意合法手を打てば7×7で左必勝。端の1手封鎖4パターンと両端同時脅威を証明。[証明](proofs/seven-direct-patterns.md)・[独立照合](verification/seven_direct_patterns.cpp)。

- **消去なしの幅4分解定理（解析的）**：空き高さが6以上の4列を0列で区切り、残りが幅2以下なら両手番で左必勝。幅4の値が0と*の両方より大きいことを示し、鏡写し戦略による幅2の下界と合成した。残数1での無条件リセットへの反例も記録。[証明](proofs/seven-four-column-sum.md)（4列の高さは6または7）。

## 研究中の候補

- **7列の保護列・一正方形定理**：右が触れない高さ6以上の列があれば、左は両手番でSを高々1回使えば勝てる。コアの正の列幅合計が5以下になることと、長さ5以下のH区間の交差性による解析的証明。[証明](proofs/protected-column-one-square.md)。
- 7×7消去なし終盤の $2,3,2$ のうち、第2列V後の右手番値 $F_R=2$ は上下界を解析的に証明済み。空盤面の $F_L=2$ は上下界とも有限戦略で証明済み。右先手の下界 $F_R\ge3$ も有限戦略で証明済み。右先手の上界も有限戦略で証明済み。残る課題は、計算機援用の固定応手表を短い直接的な数学規則に置き換えること。[研究ノート](research-notes/no-clear-2-3-2-analytic.md)。
- 幅5の高さ障壁7について、今回の有限応手証明書よりさらに短い人間向け手計算戦略を探す。
- 幅4高さ6〜9の全消去上限に関するオートマトン証明は、完全な遷移表の追加待ち。

## 資料

| ファイル | 内容 |
|---|---|
| [proofs/square-four-full-r-classification.md](proofs/square-four-full-r-classification.md) | 4×4両ルール・全r分類の有限状態帰納証明 |
| [proofs/finite-clear-budget-recurrence.md](proofs/finite-clear-budget-recurrence.md) | 4×4・5×5・6×6に共通する有限消去予算帰納法 |
| [proofs/square-four-complete-classification-certificate.md](proofs/square-four-complete-classification-certificate.md) | 旧候補Boolean式表・比較用ベクトルの保管資料（式表は正式証明に不使用） |
| [verification/verify_square_four_rule_derived_recurrence.py](verification/verify_square_four_rule_derived_recurrence.py) | 4×4の規則由来式生成・基底再計算・周期閉包の検証器 |
| [results/square-four-rule-derived-recurrence-verification.txt](results/square-four-rule-derived-recurrence-verification.txt) | 4×4有限状態帰納証明の実行ログ |
| [.github/workflows/verify-square-four.yml](.github/workflows/verify-square-four.yml) | 4×4証明検証のGitHub Actions CI |
| [RULES.md](RULES.md) | ゲームの定義・座標表現 |
| [proofs/width-two.md](proofs/width-two.md) | 幅2・消去ありの必勝戦略 |
| [proofs/width-two-no-clear.md](proofs/width-two-no-clear.md) | 幅2・消去なしの全高さ分類 |
| [proofs/width-four-barrier.md](proofs/width-four-barrier.md) | 幅4の高さ障壁 \(M_4=6\) |
| [proofs/general-reset-theorem.md](proofs/general-reset-theorem.md) | 一般幅リセット・高さ障壁帰着定理 |
| [proofs/period-two-5x3.md](proofs/period-two-5x3.md) | 幅5×高さ3の状態レベル周期2 |
| [research-notes/width-five-barrier.md](research-notes/width-five-barrier.md) | 幅5の旧候補・手計算戦略の研究履歴 |
| [results/computational-results.md](results/computational-results.md) | 正方形の勝敗、周期、初手、反例の記録 |
| [results/width-four-classification.md](results/width-four-classification.md) | 幅4の報告分類と検証範囲 |
| [results/claimed-regions.md](results/claimed-regions.md) | 証明資料待ちの追加領域 |
| [results/verification-log.md](results/verification-log.md) | 独立検証の範囲と再現方法 |
| [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md) | 未解決問題 |
| [PROVENANCE.md](PROVENANCE.md) | 出典と再現性 |
| [REFERENCES.md](REFERENCES.md) | 関連する既存研究・参考文献と本研究との相違点 |

## 証明と計算結果の区別

解析的に証明した命題、明示的な有限状態帰納証明書で証明した命題、有限範囲の独立計算、元資料に記載された未再現の報告値を区別する。全探索の勝敗出力だけでは定理としない。一方、固定遷移式・基底値・有限証明書・帰納的な周期閉包が明示されたものは有限状態の数学的証明として扱う。


> **幅4周期4の解析的下界（2026-12-11）**：G_n>=2 (n>=6, n≡2 mod4)、G_n>=3 (n>=9, n≡1 mod4)。従って右手番 A_n は n>=10, n≡2 mod4 で必要S>=3。全合法左初手と帰納法による証明。JavaScript独立再帰で高さ100まで70条件を照合、不一致0。Python再現コードは追加済み・未実行。上界は未証明。 [証明](proofs/width-four-period-four-lower-bound.md)。


> **2026-12-11 幅4中央対の監査修正**：中央(4,4)対のH枝で最小高さ3の幅2区間をSだけで処理する旧説明は誤り。孤立した高さ3列のVを予備手に使う直接応手に訂正し、必要S=1の結論は維持。JavaScriptで高さ4〜40の2,738枝を照合し不一致0。Python再現コード追加（未実行）。[修正証明](https://github.com/mui-1729/block-drop-research/blob/main/proofs/width-four-minimum-four-shared-pair.md)。周期4の上界は未解決。
