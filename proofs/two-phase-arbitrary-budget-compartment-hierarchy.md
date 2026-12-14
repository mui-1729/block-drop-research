# 任意共有予算 $r \ge 0$ の階層連鎖木合同と $\equiv_1$ 対 $\equiv_{\ge 2}$ の双方向非単調性（A）

2026-12-14 JST。永久隔離の区画群、共通有限予算 $r \ge 0$、左 V（$1\times 3$）/ S（$2\times 2$）、右 H（$3\times 1$）/ S（$2\times 2$）、通常プレイ。消去発生時は全区画の全列を下詰め（compaction）し、残予算がある限り任意の区画に縦横4連が残れば同時消去・再下詰めを連鎖（cascade）する。任意幅・任意高さの任意安定盤面を許す（独立検算は $4\times 4$）。

本稿は先行の [残数1・一般区画の差分値木合同](two-phase-budget-one-general-compartment-reduction.md) を**任意の共有予算 $r \ge 0$** へ完全拡張するとともに、予算別文脈合同 $\equiv_r$ の階層構造に関する意外な**双方向非単調性（$\equiv_1 \not\subseteq \equiv_2$ かつ $\equiv_{\ge 2} \not\subseteq \equiv_1$）**を解析的に証明する。主結果は次の三点である（構造定理・反例・同時全消去同値は Level A、$4\times 4$ 全数集計・文脈照合のみ Level B）：

1. **定理1（任意共有予算 $r \ge 0$ の階層連鎖木合同 $\mathcal{T}_r(X)$・A）**：外部下詰め・局所消去の双方に付随する確定連鎖列と到達可能連鎖回数 $K \in \{\min(s, r-1), \dots, r-1\}$ に基づく帰納的不変量 $\mathcal{T}_r(X)$ が、任意有限予算 $r \ge 0$・任意有限安定環境に対する厳密 Conway 値合同を与える。
2. **定理2（同時消去連鎖同値と $\equiv_1$ 対 $\equiv_{\ge 2}$ の双方向非単調性・A）**：
   - 共有予算の文脈合同 $\equiv_r$ は予算 $r$ に関して単調に細分化されるわけではない：$\equiv_1 \not\subseteq \equiv_2$ かつ $\equiv_{\ge 2} \not\subseteq \equiv_1$。
   - 特に、$4\times 4$ 上の受動終端三つ組 $P_1=(2,4,8,2)$（4セル）、$P_2=(3,5,9,6)$（8セル）、$P_3=(7,11,13,14)$（12セル）は、外部消去時の下詰め後に同時行消去 1 回で全員が空盤面 $(0,0,0,0)$ へ一斉消滅するため、**すべての $r \ge 2$（および $r=0$）で任意隔離環境の厳密 Conway 値が一致する**にもかかわらず、$r=1$ では不一致である（$C_1=(0,3,7,7)$ に対し $P_1+C_1$ は $\mathcal{N}$、$P_2+C_1$ は $\mathcal{P}$）。
3. **定理3（$r \ge 2$ における占有数保存商に対する厳密粗さ・A＋B）**：$r \ge 2$ でも $\mathcal{T}_r$ は列占有数ベクトル $p(X)$ や総セル数を保存する外部詰め合同より厳密に粗い。$4\times 4$ 全 16,970 受動終端区画は $\mathcal{T}_2$ でわずか 18 類（うち 17 類が異なる占有数を統合）へ、占有数 $\ge 8$・無消去深さ 1 の全 498 能動盤面も 37 類（うち 33 類が異なる占有数を統合）へ厳密圧縮される。

---

## 1. 多区画連鎖の正規化と階層連鎖木 $\mathcal{T}_r(X)$（A）

安定隔離区画の組 $(X_1,\dots,X_m)$ に対する共有予算 $r \ge 1$ の多区画消去ダイナミクスを定式化する（[外部消去合同](https://github.com/mui-1729/block-drop-research/blob/research/shared-clear-conway-enclosures/proofs/shared-clear-external-compaction-congruence.md) の規則に厳密一致）：

- 区画 $i$ の合法手 $m$ が消去を起こすとき、第 1 イベントとして共有予算が $r \to r-1$ へ減り、区画 $i$ は同時消去・下詰め後のコンパクト盤面 $Z_i^{(0)} := \operatorname{pack}(c(X_i,m))$ へ、他の全区画 $j \neq i$ は安定なので占有数を保ったまま下詰めされたコンパクト盤面 $Z_j^{(0)} := \operatorname{pack}(p(X_j))$ へ移る。
- 以後、残予算が正かつ少なくとも 1 つの区画に縦横 4 連が残る限り、4 連を持つすべての区画が一斉に同時消去・下詰めを 1 ステップ行い、共有予算が 1 減る（4 連を持たない既にコンパクトな区画は不変のまま保たれる）。

任意のコンパクト盤面 $Z$ に対し、単独での自動同時消去・下詰めを繰り返して安定に至る確定連鎖列を
$$\operatorname{chain}(Z) = \bigl(Z^{(0)}, Z^{(1)}, \dots, Z^{(s(Z))}\bigr), \qquad Z^{(0)} = Z,\quad s(Z) \ge 0$$
とする。既にコンパクトな安定盤面は追加の下詰めで変化しないため、上記の多区画連鎖ループで消費される追加ステップ数は厳密に
$$K = \min\Bigl(r-1,\; \max_{1\le j\le m} s\bigl(Z_j^{(0)}\bigr)\Bigr) = \max_{1\le j\le m} \min\bigl(s(Z_j^{(0)}),\, r-1\bigr)$$
であり、連鎖終了時の共有残予算は $r' = r - 1 - K \ge 0$、各区画 $j$ の盤面は $Z_j^{(\min(K,\, s(Z_j^{(0)})))}$ である。重要な点として、区画 $j$ が局所連鎖長 $s_j = s(Z_j^{(0)})$ を持つなら、全体の連鎖回数 $K$ は**必ず** $k_{\min}(j) := \min(s_j, r-1) \le K \le r-1$ の範囲しか取り得ない（$K < k_{\min}(j)$ は絶対に到達不能である）。

これを踏まえ、$(r, \operatorname{empty}(X))$ の辞書式整礎帰納法により、任意の安定区画 $X$ と予算 $r \ge 0$ に対し**階層連鎖木（layered cascade-tree signature）** $\mathcal{T}_r(X)$ を次で定義する：

- **$r = 0$**：$\mathcal{T}_0(X) := g_0(X)$（残数 $0$ 通常プレイの厳密 Conway 値）。
- **$r = 1$**：$\mathcal{T}_1(X) := \bigl(a(X), \mathcal{D}_L(X), \mathcal{D}_R(X), \mathcal{N}_L(X), \mathcal{N}_R(X)\bigr)$（先行稿の予算 1 差分値木）。
- **$r \ge 2$**：
  - 外部消去応答：$\operatorname{chain}(\operatorname{pack}(p(X))) = (Z^{(0)},\dots,Z^{(s)})$、$k_{\min} = \min(s, r-1)$ として
    $$\operatorname{ext}_r(X) := \Bigl(k_{\min},\; \bigl(\mathcal{T}_{r-1-K}\bigl(Z^{(\min(K,s))}\bigr)\bigr)_{K=k_{\min}}^{r-1}\Bigr).$$
  - 局所消去応答：左（右も対称）の各消去手 $m$ に対し $\operatorname{chain}(\operatorname{pack}(c(X,m))) = (W^{(0)},\dots,W^{(m_s)})$、$m_{\min} = \min(m_s, r-1)$ として
    $$\operatorname{clr}_r(X,m) := \Bigl(m_{\min},\; \bigl(\mathcal{T}_{r-1-K}\bigl(W^{(\min(K,m_s))}\bigr)\bigr)_{K=m_{\min}}^{r-1}\Bigr)$$
    を集めて重複除去した集合を $\mathcal{C}_L^{(r)}(X)$（右は $\mathcal{C}_R^{(r)}(X)$）とする。
  - 局所無消去応答：$\mathcal{N}_L^{(r)}(X) := \{\mathcal{T}_r(X') : X \xrightarrow{L,\text{no-clear}} X'\}$、$\mathcal{N}_R^{(r)}(X) := \{\mathcal{T}_r(X') : X \xrightarrow{R,\text{no-clear}} X'\}$。
  - 以上をまとめた 5 つ組を $\mathcal{T}_r(X) := \bigl(\operatorname{ext}_r(X),\, \mathcal{C}_L^{(r)}(X),\, \mathcal{C}_R^{(r)}(X),\, \mathcal{N}_L^{(r)}(X),\, \mathcal{N}_R^{(r)}(X)\bigr)$ とする。

**定理1（任意共有予算 $r \ge 0$ の階層連鎖木合同・A）.**
任意の $r \ge 0$ と任意の $m \ge 1$ 個の安定隔離区画 $X_1,\dots,X_m$ に対し、共有予算 $r$ での厳密通常プレイ Conway 値 $G_r(X_1,\dots,X_m)$ は組 $(\mathcal{T}_r(X_1),\dots,\mathcal{T}_r(X_m))$ のみから次式で厳密に定まる：
- $r = 0$：$G_0(\mathcal{T}_0(X_1),\dots,\mathcal{T}_0(X_m)) = \sum_{i=1}^m \mathcal{T}_0(X_i)$。
- $r = 1$：先行稿の定理 1 による差分値木評価 $G_1(\mathcal{T}_1(X_1),\dots,\mathcal{T}_1(X_m))$。
- $r \ge 2$：各区画 $i$ の無消去子 $\mathcal{T}'_i \in \mathcal{N}_L^{(r)}(\mathcal{T}_i)$ は $G_r(\dots,\mathcal{T}'_i,\dots)$ を与え、各消去エントリ $(m_{\min}, \mathbf{u}) \in \mathcal{C}_L^{(r)}(\mathcal{T}_i)$ は $K = \max\bigl(m_{\min},\, \max_{j\neq i} k_{\min}(\mathcal{T}_j)\bigr)$ を用いて
  $$G_{r-1-K}\bigl(\dots,\; \mathbf{u}[K - m_{\min}],\; \dots,\; \mathbf{v}_j[K - k_{\min}(\mathcal{T}_j)],\; \dots\bigr)$$
  を与える（右も対称、$\operatorname{ext}_r(\mathcal{T}_j) = (k_{\min}(\mathcal{T}_j), \mathbf{v}_j)$）。

したがって $\mathcal{T}_r(X) = \mathcal{T}_r(Y)$ ならば、任意の有限安定環境 $\mathbf{Z}$ に対して $G_r(X,\mathbf{Z}) = G_r(Y,\mathbf{Z})$（すなわち $X \equiv_r Y$）が成り立つ。

**証明.** $(r, \sum_{i=1}^m \operatorname{empty}(X_i))$ に関する辞書式帰納法による。$r=0$ は仕切り越し相互作用がない通常の選言和、$r=1$ は先行稿の定理 1 そのものである。$r \ge 2$ とする。区画 $i$ での任意の左合法手 $m$（右も対称）は：
1. 無消去手 $X_i \to X'_i$ なら残予算 $r$ 不変・他区画不変・総空きセル数厳密減少なので、帰納法の仮定より遷移先値は $G_r(\dots,\mathcal{T}_r(X'_i),\dots)$ に一致し、$\mathcal{N}_L^{(r)}$ の重複除去は値を変えない。
2. 消去手なら、前述の通り全体の連鎖回数は $K = \max\bigl(m_{\min},\, \max_{j\neq i} k_{\min}(X_j)\bigr)$ に一致し、常に $m_{\min} \le K \le r-1$ かつ $k_{\min}(X_j) \le K \le r-1$ が成り立つため、ベクトル添字 $K - m_{\min}$ および $K - k_{\min}(X_j)$ はすべて定義域内に収まる。連鎖終了後の残予算は $r - 1 - K < r$ であり、各区画は厳密に確定連鎖列の $\min(K, s)$ 番目へ到達するため、帰納法の仮定より遷移先値は上式に厳密一致する。

左右全オプション値の集合が重複除去を法として一致するため、厳密 Conway 等値が従う。$\square$

---

## 2. 同時消去連鎖同値と $\equiv_1$ 対 $\equiv_{\ge 2}$ の双方向非単調性（A）

**補題（全 $r \ge 2$ 同時消去連鎖同値・A）.**
$P, Q$ をともに合法手を持たない安定な受動終端区画とする。$\operatorname{pack}(p(P))$ と $\operatorname{pack}(p(Q))$ がいずれも 1 ステップの同時消去で**同一の**安定コンパクト盤面 $W$ へ遷移する（すなわち $s(\operatorname{pack}(p(P))) = s(\operatorname{pack}(p(Q))) = 1$ かつ $Z_P^{(1)} = Z_Q^{(1)} = W$）ならば、**すべての $r \ge 2$（および $r = 0$）** に対し $\mathcal{T}_r(P) = \mathcal{T}_r(Q)$、よって $P \equiv_r Q$ が成り立つ。

**証明.** $r = 0$ では両者とも合法手なしなので $g_0(P) = g_0(Q) = 0$。$r \ge 2$ では、$P, Q$ ともに $\mathcal{C}_L^{(r)} = \mathcal{C}_R^{(r)} = \mathcal{N}_L^{(r)} = \mathcal{N}_R^{(r)} = \emptyset$ である。また $s = 1 \le r - 1$ より $k_{\min} = \min(1, r-1) = 1$ であり、到達可能な任意の $K \in \{1,\dots,r-1\}$ に対して $\min(K, 1) = 1$ なので $Z_P^{(\min(K,1))} = W = Z_Q^{(\min(K,1))}$。したがって $\operatorname{ext}_r(P) = \bigl(1,\, (\mathcal{T}_{r-1-K}(W))_{K=1}^{r-1}\bigr) = \operatorname{ext}_r(Q)$ となり、$\mathcal{T}_r(P) = \mathcal{T}_r(Q)$。定理 1 よりすべての $r \ge 2$ で $P \equiv_r Q$ である。$\square$

**定理2（$\equiv_1$ 対 $\equiv_{\ge 2}$ の双方向非単調性・A）.**
$4\times 4$ 安定隔離区画の共有予算文脈合同 $\equiv_r$ について、次がいずれも成立する：
1. **$\equiv_1 \not\subseteq \equiv_2$**：$X_1=(0,7,9,14)$、$Y_1=(0,11,13,14)$ は $X_1 \equiv_1 Y_1$ を満たすが、$X_1 \not\equiv_2 Y_1$ である（環境 $C=(1,1,1,0)$ に対し $r=2$ で $X_1+C \in \mathcal{P}$、$Y_1+C \in \mathcal{L}$）。
2. **$\equiv_{\ge 2} \not\subseteq \equiv_1$（かつ全 $r \ge 2$ 同時合同の厳密粗さ）**：受動終端三つ組
   $$P_1 = (2,4,8,2)\;[4\text{セル}], \qquad P_2 = (3,5,9,6)\;[8\text{セル}], \qquad P_3 = (7,11,13,14)\;[12\text{セル}]$$
   は**すべての $r \ge 2$（および $r = 0$）** について $P_1 \equiv_r P_2 \equiv_r P_3$ を満たすが、$P_1 \not\equiv_1 P_2$ である（環境 $C_1=(0,3,7,7)$ に対し $r=1$ で $P_1+C_1 \in \mathcal{N}$、$P_2+C_1 \in \mathcal{P}$）。

**証明.**
1. 先行稿の定理 3（証人 A）により $\mathcal{T}_1(X_1) = \mathcal{T}_1(Y_1)$、よって $X_1 \equiv_1 Y_1$。一方、$r=2$ で $C=(1,1,1,0)$ と並べたとき、$X_1, Y_1$ の下詰め盤面 $\operatorname{pack}(p(X_1))=(0,7,3,7)$ と $\operatorname{pack}(p(Y_1))=(0,7,7,7)$ はともに安定（列 $0$ が空なので $s=0$）であるが、$C$ で初回消去が起きて残予算 $r'=1$ へ移行した後に観測される $\mathcal{T}_1((0,7,3,7))$ と $\mathcal{T}_1((0,7,7,7))$ が異なる。実際に $r=2$ の $X_1+C$ と $Y_1+C$ は後述の厳密値・生セル集合照合の双方でそれぞれ $\mathcal{P}$ と $\mathcal{L}$ に分離される。
2. 各列のビット表現より：
   - $P_1=(0010_2, 0100_2, 1000_2, 0010_2)$：占有数 $(1,1,1,1)$（4セル）、最上段高さ $(2,3,4,2)$、各段のビット積 $0$・満列なし（安定）。V は空き $\le 2$ で不能、S は全隣接対に高さ $\ge 3$ があり不能、H は列 2 が高さ 4 で不能。よって受動終端。下詰め $\operatorname{pack}(p(P_1)) = (1,1,1,1)$ は最下 1 行が満行となり 1 ステップ同時消去で $(0,0,0,0)$ へ移る。
   - $P_2=(0011_2, 0101_2, 1001_2, 0110_2)$：占有数 $(2,2,2,2)$（8セル）、最上段高さ $(2,3,4,3)$、安定かつ受動終端。下詰め $\operatorname{pack}(p(P_2)) = (3,3,3,3)$ は下 2 行（マスク $3$）が**同時に**満行となり、1 ステップの同時消去で一挙に $(0,0,0,0)$ へ移る。
   - $P_3=(0111_2, 1011_2, 1101_2, 1110_2)$：占有数 $(3,3,3,3)$（12セル）、最上段高さ $(3,4,4,4)$、安定かつ受動終端。下詰め $\operatorname{pack}(p(P_3)) = (7,7,7,7)$ は下 3 行（マスク $7$）が**同時に**満行となり、1 ステップの同時消去で一挙に $(0,0,0,0)$ へ移る。
   
   以上より、3 盤面はすべて補題の仮定（$s=1,\; W=(0,0,0,0)$）を満たすから、すべての $r \ge 2$ および $r = 0$ で $P_1 \equiv_r P_2 \equiv_r P_3$。
   他方、$r = 1$ では外部消去後の下詰め時点で予算が $0$ に達するため二次連鎖は起きず、$P_1$ は空き高さ $(3,3,3,3)$、$P_2$ は空き高さ $(2,2,2,2)$ の残数 $0$ 盤面となる。$g_0(3,3,3,3) \neq g_0(2,2,2,2)$（実際に $C_1=(0,3,7,7)$ に対し $r=1$ で $P_1+C_1 \in \mathcal{N}$、$P_2+C_1 \in \mathcal{P}$）なので $P_1 \not\equiv_1 P_2$。$\square$

---

## 3. $r \ge 2$ における厳密粗さと $4\times 4$ 独立有限検算（B）

検算スクリプト [verify_two_phase_arbitrary_budget_compartments.py](../verification/verify_two_phase_arbitrary_budget_compartments.py) を `python -B verification/verify_two_phase_arbitrary_budget_compartments.py` で実行した結果をそのまま記録する（固定乱数シード `1729`、列マスク直接厳密 Conway DAG 評価 `direct_val`、階層木評価 `eval_Tr`、および独立な生セル集合多段連鎖ソルバ `cellwin_r` の三重照合）：

- **定理1（$r = 2$ での階層連鎖木評価の一致）**：ランダム能動／混合ペア **40** 組について `direct_val((x, y), 2)` と `eval_Tr((Tr(x, 2), Tr(y, 2)), 2)` の厳密 Conway 等値比較を実行し不一致 **0**。さらにその先頭 **20** 組（**40** 手番）を独立な生セル集合ソルバ `cellwin_r` と照合し不一致 **0**。
- **定理2（双方向非単調性と全 $r \ge 2$ 同時消去同値）**：
  - $\equiv_1 \not\subseteq \equiv_2$：`X1=(0,7,9,14)` 対 `Y1=(0,11,13,14)` を `C=(1,1,1,0)` で比較し、$r=1$ での厳密等値および $r=2$ での $\mathcal{P}$ 対 $\mathcal{L}$ 分離を `direct_val` と `cellwin_r` 双方で確認（不一致 **0**）。
  - $\equiv_{\ge 2} \not\subseteq \equiv_1$：`P1=(2,4,8,2)`（4セル）、`P2=(3,5,9,6)`（8セル）、`P3=(7,11,13,14)`（12セル）の安定性・受動性・1 ステップ同時全消去・$\mathcal{T}_0,\mathcal{T}_2,\mathcal{T}_3$ 一致を確認。$r=1$ では `C1=(0,3,7,7)` により $P_1+C_1 \in \mathcal{N}$ 対 $P_2+C_1 \in \mathcal{P}$ の厳密分離を確認（`direct_val`＋`cellwin_r`）。さらにランダム環境 **20** 個の $r=2$ 照合（厳密 Conway 値＋生セル集合 **120** 手番）およびランダム環境 **10** 個の $r=3$ 照合（生セル集合 **60** 手番）ですべて一致（不一致 **0**）。
- **定理3（$r = 2$ における受動・能動区画の厳密粗さ集計）**：
  - $4\times 4$ 安定受動終端盤面の全数走査：**16,970** 盤面 → $\mathcal{T}_2$ 等値類 **18** 種類（うち **17** 類が異なる占有数ベクトルを統合；特に 4・8・12 セルを 1 類に統合）。
  - $4\times 4$ 浅い能動盤面（占有数 $\ge 8$、無消去深さ 1）の全数走査：**498** 盤面 → $\mathcal{T}_2$ 等値類 **37** 種類（うち **33** 類が異なる占有数ベクトルを統合；本浅層範囲の非鏡映類は 0）。具体能動証人 `(0,3,13,14)`（$p=(0,2,3,3)$）対 `(13,14,3,0)`（$p=(3,3,2,0)$）をランダム環境 **20** 個の $r=2$ で照合（厳密 Conway 値＋生セル集合 **80** 手番）し、不一致 **0**。

### 適用限界

- 本稿の定理は永久隔離された区画群に限定され、仕切りなしの物理連結（境界を跨ぐ H/S 着手や横 4 連）に対する合同性は主張しない。
- $\mathcal{T}_r(X)$ は任意共有予算 $r \ge 0$ に対する厳密十分不変量であり、文脈商の最小同値類であることや多項式時間計算可能性は主張しない。
- 既存ブランチ方針に従い新規ファイルのみを追加し、`main` への統合条件は未達成である。
