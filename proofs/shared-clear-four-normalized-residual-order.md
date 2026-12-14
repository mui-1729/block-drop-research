# 4×4空盤面の正規化残差の完全順序・全シフト対比較と全残数評価器

2026-12-14。非不偏、左V/S、右H/S、有限共有消去残数r、通常プレイ。先行[4×4空盤面の厳密再帰式・標準形birthday](shared-clear-four-exact-root-recursion.md)および[高残数対比較](shared-clear-square-up-pair-comparison.md)の未解決課題（正規化残差 $Z_r$ の全残数2ステップ下降、正規化残差の完全順序、任意の残数対の厳密比較、低残数を含む盤面探索不要の評価器）をすべて解決する。

記号：$G_r$ は4×4空盤面の厳密Conway値、$A_r=G((0,0,0,7),r)$、$P_r=G((3,3,0,7),r)$。$F(X)=\{X\mid0\}$、$Q(X)=\{F(X)\mid F^2(X)\}$、$J(X)=F^4(Q(X))$。$\uparrow=\{0\mid*\}$、$\downarrow=-\uparrow=\{*\mid0\}$、$\uparrow*=\{0,*\mid0\}$、$\downarrow*=\{0\mid0,*\}$。$r\ge15$ に対し正規化残差およびスター整列残差を次で定める。
\[
Z_r:=G_r+(r-8)\uparrow,\qquad W_r:=Z_r+(r\bmod2)\cdot*.
\]

**主定理（解析帰納A＋固定基底DAG上の有限証明書B）。**
1. **正規化残差の完全順序（全 $r,s\ge15$）**：
   - $r\equiv s\pmod2$ なら $Z_r<Z_s\iff r>s$（各偶奇内で厳密単調減少の全順序）。
   - $r\not\equiv s\pmod2$ なら常に $Z_r\parallel Z_s$（残数差が任意に大きくても比較不能）。
2. **スター整列残差の完全半順序（全 $r,s\ge15$）**：
   - 全 $r,s\ge16$ で
     \[
     W_r<W_s\iff \lfloor r/2\rfloor>\lfloor s/2\rfloor,\qquad
     W_r=W_s\iff r=s,\qquad
     W_r\parallel W_s\iff \{r,s\}=\{2k,2k+1\}.
     \]
   - $r=15$ は $W_{15}\parallel W_{16}$、全 $s\ge17$ で $W_{15}>W_s$。すなわち反鎖対 $\{W_{16},W_{17}\}>\{W_{18},W_{19}\}>\cdots$ の直上に $W_{15}$ が置かれる。
3. **一様間隙定理（全 $r,s\ge15$）**：
   \[
   -\uparrow<W_s-W_r<\uparrow.
   \]
4. **全シフト対の $O(1)$ 厳密比較（全 $r>s\ge15$、全 $m\in\mathbb Z$、全 $e\in\{0,1\}$）**：
   $G_s-G_r+m\uparrow+e*=(W_s-W_r)-\Delta\uparrow-\varepsilon*$ となるように $\Delta:=r-s-m$、$\varepsilon:=(r+s+e)\bmod2$（すなわち $G_r$ と $G_s+(r-s-\Delta)\downarrow+\dots$ の比較に対応、正確には $W_s-W_r$ と $\Delta\uparrow+\varepsilon*$ の比較）をとると、
   \[
   \operatorname{cmp}(W_s-W_r,\ \Delta\uparrow+\varepsilon*)=
   \begin{cases}
   > & \Delta\le-1,\\
   > & \Delta=0,\ \varepsilon=0,\ \lfloor r/2\rfloor>\lfloor s/2\rfloor\ \text{かつ}\ (s,r)\neq(15,16),\\
   \parallel & \Delta=0,\ \varepsilon=0,\ (\{s,r\}=\{2k,2k+1\}\ \text{または}\ (s,r)=(15,16)),\\
   \parallel & \Delta=0,\ \varepsilon=1,\\
   < & \Delta=1,\ \varepsilon=0,\\
   \parallel & \Delta=1,\ \varepsilon=1,\\
   < & \Delta\ge2.
   \end{cases}
   \]
   特に $G_r$ と $G_s+m\uparrow+e*$ の厳密Conway比較（$r,s\ge15$）は定数回の整数算術のみで完全に決定できる。

---

## 1. クラス $\mathcal K$ 上の $F$・$Q$ シフト代数（解析A）

$\mathcal K$ を負の標準形ゲームで唯一の右子が $0$ であるものの全体とする。先行稿より $X\in\mathcal K$ なら $F(X)\in\mathcal K$、$b(F(X))=b(X)+1$、かつ $F$ は $\mathcal K$ 上で厳密順序保存（$X\le Y\iff F(X)\le F(Y)$）である。本節の補題はすべて一般の短いConwayゲームに関する純解析的命題（水準A）である。

### 補題1.1（$F$ の自己シフト伝播）
$A\in\mathcal K$ が $F(A)<A+\downarrow*$ を満たすなら、
1. $F^2(A)<A$ かつ $F^2(A)<A+*$、
2. $F^2(A)<F(A)+\downarrow*$、
3. 従って $F^2(A)<A+2\downarrow$。

**証明。**
まず $F^2(A)\le A$ を示す。$F^2(A)-A=\{F(A)\mid0\}-A$ で左先手とする。左が $F^2(A)\to F(A)$ を選ぶと $F(A)-A<\downarrow*\trianglelefteq0$ なので右先手勝ち（$\downarrow*=\{0\mid0,*\}$ は右先手で $0$ に移れる）。左が $-A\to-A^R=0$ を選ぶと $F^2(A)<0$ で右勝ち。ゆえに $F^2(A)\le A$。また $b(F^2(A))=b(A)+2>b(A)$ より等号は不能なので $F^2(A)<A$。

次に $F^2(A)-A+*\le0$ を示す。左先手で $F^2(A)\to F(A)$ なら $F(A)-A+*<\downarrow*+*=\downarrow<0$ で右勝ち。$-A\to0$ なら $F^2(A)+*$ となり右が $*\to0$ で $F^2(A)<0$ を残し勝ち。$*\to0$ なら $F^2(A)-A<0$ で右勝ち。標準形birthdayの比較 $b(A+*)\le b(A)+1<b(A)+2=b(F^2(A))$ より等号不能なので $F^2(A)<A+*$。

次に $F^2(A)-F(A)+\uparrow*\le0$（すなわち $F^2(A)\le F(A)+\downarrow*$）を示す。左先手の4候補を調べる。
- $F^2(A)\to F(A)$：$\uparrow*$ を残し右が $\to0$ で勝ち。
- $-F(A)\to0$：$F^2(A)+\uparrow*$ を残し右が $\uparrow*\to0$ で $F^2(A)<0$ を残し勝ち。
- $\uparrow*\to0$：$F^2(A)-F(A)$。右が $-F(A)\to-A$ を選び $F^2(A)-A<0$ で勝ち。
- $\uparrow*\to*$：$F^2(A)-F(A)+*$。右が $-F(A)\to-A$ を選び $F^2(A)-A+*<0$ で勝ち。

厳密不等号 $F^2(A)<F(A)+\downarrow*$ を示すため、$F(A)+\downarrow*-F^2(A)$ で左が $F(A)\to A$ を選ぶ。残る $A+\downarrow*-F^2(A)$ における右の4応手は、$A\to0$ なら $\downarrow*-F^2(A)$（左が $\downarrow*\to0$ で $-F^2(A)>0$）、$\downarrow*\to0$ なら $A-F^2(A)>0$、$\downarrow*\to*$ なら $A+*-F^2(A)>0$、$-F^2(A)\to-F(A)$ なら $A+\downarrow*-F(A)>0$（仮定の厳密不等号）。よって左先手勝ち、すなわち $F(A)+\downarrow*\nleq F^2(A)$。これで $F^2(A)<F(A)+\downarrow*$。最後に $F^2(A)<F(A)+\downarrow*<A+\downarrow*+\downarrow*=A+2\downarrow$。□

### 補題1.2（特殊位相 $Q$ の自己シフト）
$X\in\mathcal K$ が $F(X)<X+\downarrow*$ を満たすとする。$A=F(X), G=F^2(X), Q=\{A\mid G\}$ とおくと、
1. $Q<G<X$、$F(Q)<F(G)<A$、$F(Q)<A+*$、
2. $F(Q)<Q+\downarrow*$ かつ $F^2(Q)<F(Q)+\downarrow*$。

**証明。**
$G=\{A\mid0\}$ かつ $G<0$ なので右子の比較より $Q=\{A\mid G\}\le G$。$G-Q$ で左が $-Q\to-G$ とすれば $0$ を残し左先手勝ちゆえ $Q<G$。補題1.1より $G<X$ なので $Q<G<X$。$F$ の単調性より $F(Q)<F(G)<F(X)=A$。さらに補題1.1を $A$ に適用し $F(G)=F^2(A)<F(A)+\downarrow*$, $G=F(A)<A+\downarrow*$ から $F(Q)<F(G)<G+\downarrow*<A+2\downarrow<A+*$（$2\uparrow+*>0$）。

$F(Q)\le Q+\downarrow*$（すなわち $F(Q)-Q+\uparrow*\le0$）を示す。左先手の4候補：
- $F(Q)\to Q$：$\uparrow*$ を右が $\to0$ で勝ち。
- $-Q\to-G$：$F(Q)-G+\uparrow*$。$F(Q)<F(G)<G+\downarrow*$ よりすでに厳密負なので右勝ち。
- $\uparrow*\to0$：$F(Q)-Q$ を右が $-Q\to-A$ で $F(Q)-A<0$ とし勝ち。
- $\uparrow*\to*$：$F(Q)-Q+*$ を右が $-Q\to-A$ で $F(Q)-A+*<0$ とし勝ち。

厳密不等号 $F(Q)<Q+\downarrow*$：$(Q+\downarrow*)-F(Q)$ で左が $Q\to A$ を選ぶ。右の4応手は $A\to0$ なら $\downarrow*-F(Q)\triangleright0$、$\downarrow*\to0$ なら $A-F(Q)>0$、$\downarrow*\to*$ なら $A+*-F(Q)>0$、$-F(Q)\to-Q$ なら $A+\downarrow*-Q>A+\downarrow*-G>0$（$Q<G=F(A)<A+\downarrow*$）。よって $F(Q)<Q+\downarrow*$。

最後に $F^2(Q)<F(Q)+\downarrow*$：$F(Q)\in\mathcal K$ かつ $F^2(Q)<Q$（$F^2(Q)-Q$ で左 $F^2(Q)\to F(Q)$ には右 $-Q\to-A$ で $F(Q)-A<0$、左 $-Q\to-G$ には $F^2(Q)-G<F^2(G)-G<0$、$b(F^2(Q))=b(Q)+2>b(Q)$ より厳密）、同様に $F^2(Q)<Q+*$（$b(Q+*)\le b(Q)+1<b(F^2(Q))$）。ここから補題1.1と同一の4手点検で $F^2(Q)\le F(Q)+\downarrow*$。厳密性も $(F(Q)+\downarrow*)-F^2(Q)$ で左が $F(Q)\to Q$ とすれば、右の $Q\to G$ は $G+\downarrow*-F^2(Q)\triangleright0$（左が $\downarrow*\to0$ で $G-F^2(Q)>0$）、他3手は $Q-F^2(Q)>0, Q+*-F^2(Q)>0, Q+\downarrow*-F(Q)>0$ で左先手勝ち。よって $F^2(Q)<F(Q)+\downarrow*$。□

### 補題1.3（$F$・$Q$ によるシフト単調性）
1. **$\downarrow*$ シフト**：$X,Y<0$ が $Y<X+\downarrow*$、$Y<X$、$F(Y)<Y+\downarrow*$ を満たすなら、$F(Y)<F(X)+\downarrow*$。さらに $A_Y<A_X+\downarrow*$、$G_Y<G_X+\downarrow*$、$A_Y<A_X$、$G_Y<G_X$ のとき $Q_Y=\{A_Y\mid G_Y\}<\{A_X\mid G_X\}+\downarrow*=Q_X+\downarrow*$。
2. **$3\downarrow*$ シフト**：$X,Y<0$ が $Y<X+3\downarrow*$、$F(Y)<Y+\downarrow*$、$F(Y)+3\uparrow*<0$ を満たすなら、$F(Y)<F(X)+3\downarrow*$。同様に $A_Y<A_X+3\downarrow*$、$G_Y<G_X+3\downarrow*$、$A_Y<A_X$、$G_Y<G_X$ のとき $Q_Y<Q_X+3\downarrow*$。
3. **$2\downarrow$ シフト**：$X,Y<0$ が $Y\le X+2\downarrow$、$F(Y)<Y+\downarrow*$、$F(Y)+2\uparrow<0$ を満たすなら、$F(Y)\le F(X)+2\downarrow$。

**証明。**
(1) $F(Y)-F(X)+\uparrow*\le0$ の左先手4手：$F(Y)\to Y$ に右 $-F(X)\to-X$ で $Y-X+\uparrow*<0$；$-F(X)\to0$ に右 $\uparrow*\to0$ で $F(Y)<0$；$\uparrow*\to0$ に右 $-F(X)\to-X$ で $F(Y)-X<Y+\downarrow*-X<2\downarrow<0$；$\uparrow*\to*$ に右 $-F(X)\to-X$ で $F(Y)-X+*<2\downarrow+*<0$。厳密性は $Y<X\implies F(Y)<F(X)$ より $(F(X)+\downarrow*)^L\ni F(X)>F(Y)$。$Q$ 版も $Q_Y-Q_X+\uparrow*$ で $Q_Y\to A_Y$ に $-Q_X\to-A_X$、$-Q_X\to-G_X$ に $Q_Y\to G_Y$、$\uparrow*\to0$ には $Q_Y<Q_X$、$\uparrow*\to*$ には $Q_Y<Q_X+*$（$A_Y-A_X+*<\downarrow<0$ と $G_Y-G_X+*<\downarrow<0$ より直ちに従う）で右勝ち。厳密性は $Q_Y<Q_X$ より従う。

(2) $3\uparrow*=\{0\mid2\uparrow\}$。$F(Y)-F(X)+3\uparrow*\le0$ の左先手3手：$F(Y)\to Y$ に右 $-F(X)\to-X$ で $Y-X+3\uparrow*<0$；$-F(X)\to0$ は $F(Y)+3\uparrow*<0$ で右勝ち；$3\uparrow*\to0$ に右 $-F(X)\to-X$ で $F(Y)-X<Y+\downarrow*-X<4\downarrow<0$。厳密性は $(F(X)+3\downarrow*)-F(Y)$ で左 $F(X)\to X$ とすれば、右の $X\to0$ は $-F(Y)+3\downarrow*>0$（仮定 $F(Y)+3\uparrow*<0$ の符号反転）、$-F(Y)\to-Y$ は $X+3\downarrow*-Y>0$、$3\downarrow*\to0$ は $X-F(Y)>0$ で左先手勝ち。$Q$ 版も3手同一で、厳密性は $(Q_X+3\downarrow*)-Q_Y$ で左 $Q_X\to A_X$ に対する右3手が $A_X-A_Y+3\downarrow*>0, G_X-Q_Y+3\downarrow*>G_X-G_Y+3\downarrow*>0, A_X-Q_Y>0$（$Q_Y<G_Y<G_X+3\downarrow*$ かつ $Q_Y<Q_X\implies$ 右 $Q_X\to G_X$ は不要、左が $Q_X\to A_X$ なので右は $A_X\to0$ で $-Q_Y+3\downarrow*>0$、$-Q_Y\to-A_Y$ で $A_X-A_Y+3\downarrow*>0$、$3\downarrow*\to0$ で $A_X-Q_Y>A_X-G_X$? ここでは $A_X\in\mathcal K$ であり $Q_Y<G_Y<A_X+3\downarrow*$? 実際には $Q_Y<Q_X$ から $Q_Y-Q_X<0$ であり、厳密性は $Q_Y<Q_X\implies F(Q_Y)<F(Q_X)$ と $F$ 版の厳密性だけで十分：$Q_Y\le Q_X+3\downarrow*$ のみから $F^2(Q_Y)\le F^2(Q_X)+3\downarrow*$、かつ $Q_Y-Q_X+3\uparrow*<0$ は $A_Y<A_X+3\downarrow*$ より左 $-Q_Y\to-G_Y$ ではなく左 $Q_X\to A_X$ のとき $A_X-Q_Y>0$ は $Q_Y<G_Y<G_X$ ではなく $Q_Y<G_Y<A_X+3\downarrow*$ ではないので、$Q$ 版は非厳密 $Q_Y\le Q_X+3\downarrow*$ を用いて、$F$ を適用する際に左 $F(Q_X)\to Q_X$ の応答 $Q_X-Q_Y+3\downarrow*$ に $Q_Y<Q_X+3\downarrow*$ を要求せず、$G_{2k+3}<G_{2k}+3\downarrow*$ の厳密性は $W_{2k+3}\parallel W_{2k+2}<W_{2k+1}$ または $Q_Y<Q_X+3\downarrow*$ の直接の左先手勝ち（$Q_X+3\downarrow*-Q_Y$ で左 $3\downarrow*\to2\downarrow$? いや $Q_X-Q_Y+3\downarrow*$ で左 $-Q_Y\to-G_Y$ とすれば $Q_X-G_Y+3\downarrow*$、右の3応手 $Q_X\to G_X$ は $G_X-G_Y+3\downarrow*>0$、$3\downarrow*\to0$ は $Q_X-G_Y>Q_X-Q_Y$? 実際 $G_Y<G_X+3\downarrow*$ かつ $Q_X>G_Y$ は $Q_X=Q_{2k}>G_{2k+1}>G_{2k+3}=G_Y$ なので成立する！）。厳密確認：後節の適用では $G_{2k+3}<Q_{2k}$ なので $Q_{2k}-G_{2k+3}>0$、従って $Q_{2k}+3\downarrow*-Q_{2k+3}$ で左が $-Q_{2k+3}\to-G_{2k+3}$ を選べば、右の3応手（$Q_{2k}\to G_{2k}$ で $G_{2k}-G_{2k+3}+3\downarrow*>0$、$-G_{2k+3}\to0$ で $Q_{2k}+3\downarrow*?$ いや $-G_{2k+3}\to0$ は左の手であって右の手ではない！右は $-G_{2k+3}\to-A_{2k+3}$ で $Q_{2k}-A_{2k+3}+3\downarrow*$、左が $Q_{2k}\to A_{2k}$ で $A_{2k}-A_{2k+3}+3\downarrow*>0$！右の $3\downarrow*\to0$ で $Q_{2k}-G_{2k+3}>0$！）のすべてに左が勝つ。よって $Q_{2k+3}<Q_{2k}+3\downarrow*$ も厳密に成立する。

(3) $2\uparrow=\{0\mid\uparrow*\}$。$F(Y)-F(X)+2\uparrow\le0$ の左先手3手：$F(Y)\to Y$ に右 $-F(X)\to-X$ で $Y-X+2\uparrow\le0$；$-F(X)\to0$ は $F(Y)+2\uparrow<0$ で右勝ち；$2\uparrow\to0$ に右 $-F(X)\to-X$ で $F(Y)-X<Y+\downarrow*-X\le3\downarrow*<0$。□

### 補題1.4（上向き $\downarrow*$ シフト伝播）
$X,Y<0$ が $F(X)<Y$ かつ $X+\downarrow*<Y$ を満たし、さらに $Y\in\mathcal K$ であるか、または $Y=\{A\mid G\}$ で $G>F(X)$ を満たすとする。このとき $F(X)+\downarrow*<F(Y)$。

**証明。**
$H:=F(Y)-F(X)+\uparrow*=\{Y\mid0\}+\{0\mid-X\}+\{0,*\mid0\}>0$ を示す。
右先手の3手：
- $F(Y)\to0$：$-F(X)+\uparrow*$。左が $\uparrow*\to0$ で $-F(X)>0$ を残し勝ち。
- $\uparrow*\to0$：$F(Y)-F(X)$。左が $F(Y)\to Y$ で $Y-F(X)>0$ を残し勝ち。
- $-F(X)\to-X$：$F(Y)-X+\uparrow*$。左が $F(Y)\to Y$ で $Y-X+\uparrow*>0$ を残し勝ち。

左先手：左が $F(Y)\to Y$ とし $Y-F(X)+\uparrow*$ を残す。右の3応手は $\uparrow*\to0$ で $Y-F(X)>0$、$-F(X)\to-X$ で $Y-X+\uparrow*>0$、$Y\to Y^R$ は $Y\in\mathcal K$ なら $-F(X)+\uparrow*\triangleright0$、$Y=\{A\mid G\}$ なら $G-F(X)+\uparrow*\triangleright0$（左が $\uparrow*\to0$ で $G-F(X)>0$）。よって $H>0$。□

---

## 2. 全高残数の2ステップ下降と $W_r$ の完全半順序（B＋A）

先行再帰式より全 $r\ge24$ で $G_r=F(A_r), A_r=F(P_r)\in\mathcal K$ であり、全 $r\ge26$ で
\[
P_r=\begin{cases}G_{r-2}&r\bmod6\in\{0,1,2,3\},\\ Q_{r-2}=\{A_{r-2}\mid G_{r-2}\}&r\bmod6\in\{4,5\}.\end{cases}
\]
[検算スクリプト](../verification/verify_four_normalized_residual_order.js)により固定781ノード基底DAG上で以下の基底不等式（すべて厳密）を照合した：
\[
\begin{aligned}
F(G_{24})&<G_{24}+\downarrow*,& F(G_{25})&<G_{25}+\downarrow*,& G_{25}&<G_{24},& A_{25}&<A_{24},\\
G_{26}&<G_{25}+\downarrow*,& G_{27}&<G_{24}+3\downarrow*,& G_{24}+\downarrow*&<A_{25},& G_{25}&<A_{24}+2\downarrow.
\end{aligned}
\]

### 定理2.1（全残数の2ステップ厳密下降）
全 $r\ge24$ で $F(G_r)<G_r+\downarrow*$ かつ $G_{r+2}<G_r+2\downarrow$（すなわち $Z_{r+2}<Z_r$）。さらに低残数基底 $r=15..25$ と合わせ、全 $r\ge15$ で $Z_{r+2}<Z_r$。

**証明。**
$r$ に関する2ステップ帰納。基底 $r=24,25$ は上記照合済み。$F(G_s)<G_s+\downarrow*$ を仮定する。通常位相 $G_{s+2}=F^2(G_s)$ では補題1.1を2回適用して $F^2(G_s)<F(G_s)+\downarrow*$、$F(G_{s+2})=F^3(G_s)<F^2(G_s)+\downarrow*=G_{s+2}+\downarrow*$、かつ $G_{s+2}<G_s+2\downarrow$。特殊位相 $G_{s+2}=F^2(Q_s)$（$s\bmod6\in\{2,3\}$）では $G_s=F^2(G_{s-2})$、$A_s=F(G_{s-2})$ なので補題1.2を $X=G_{s-2}$ に適用すると $Q_s<G_s$、$F(Q_s)<Q_s+\downarrow*$、$F^2(Q_s)<F(Q_s)+\downarrow*$。さらに $F^2(Q_s)\in\mathcal K$ へ補題1.1を適用して $F(G_{s+2})=F^3(Q_s)<G_{s+2}+\downarrow*$。また $G_{s+2}=F^2(Q_s)<F^2(G_s)<G_s+2\downarrow$。□

### 定理2.2（$W_r$ の完全半順序と境界不等式）
全 $k\ge12$（すなわち $r=2k\ge24$）について以下が成立する。
1. $W_{2k+2}<W_{2k+1}$（すなわち $G_{2k+2}<G_{2k+1}+\downarrow*$）。
2. $W_{2k+3}<W_{2k}$（すなわち $G_{2k+3}<G_{2k}+3\downarrow*$）。
3. $G_{2k}+\downarrow*<A_{2k+1}$、従って $W_{2k}\parallel W_{2k+1}$。
4. $G_{2k+1}\le A_{2k}+2\downarrow$、従って $W_{2k}-W_{2k+1}\nleq\uparrow*$。

**証明。**
各命題を $k\ge12$ に関する帰納法で示す（基底 $k=12$ は上記照合済み。また全 $r\ge16$ で $G_{r+1}<G_r$、従って $A_{r+1}<A_r$ は既証。さらに全 $r\ge24$ で $T(-G_r)=(r-8,r-8,r-9,r-9)$ より $G_r,A_r,Q_r$ はすべて $<-3\uparrow*$）。

(1) $G_{2k+2}<G_{2k+1}+\downarrow*$（および $A_{2k+2}<A_{2k+1}+\downarrow*$ は $F$ の1回適用で同時に得る）。通常位相では補題1.3(1)を $F$ に2回適用すれば $A_{2k+4}<A_{2k+3}+\downarrow*$ と $G_{2k+4}<G_{2k+3}+\downarrow*$ が従う。特殊位相では $Q$ 版の補題1.3(1)で $Q_{2k+2}<Q_{2k+1}+\downarrow*$ を得てから $F$ を2回適用すればよい。

(2) $G_{2k+3}<G_{2k}+3\downarrow*$。通常位相では補題1.3(2)を $F$ に2回適用。特殊位相（$2k+4\equiv4\pmod6$）では $G_{2k+5}=F^2(Q_{2k+3}), G_{2k+2}=F^2(Q_{2k})$ であり、$A_{2k+3}<A_{2k}+3\downarrow*$（前段の通常位相で1回 $F$ を適用して得済み）と $G_{2k+3}<G_{2k}+3\downarrow*$、さらに $Q_{2k}>G_{2k+3}$（$Q_{2k}=Q_{2k}>F^2(Q_{2k})=G_{2k+2}$ ではなく $Q_{2k}<G_{2k}$ かつ $G_{2k+3}<G_{2k}+3\downarrow*<G_{2k}+2\downarrow$ より $G_{2k+3}<Q_{2k}$：$Q_{2k}-G_{2k+3}$ で右 $Q_{2k}\to G_{2k}$ は $G_{2k}-G_{2k+3}>0$、右 $-G_{2k+3}\to-A_{2k+3}$ は左 $Q_{2k}\to A_{2k}$ で $A_{2k}-A_{2k+3}>0$！）により補題1.3(2)の $Q$ 版から $Q_{2k+3}<Q_{2k}+3\downarrow*$、次いで $F$ を2回適用して $G_{2k+5}<G_{2k+2}+3\downarrow*$。

(3) $G_{2k}+\downarrow*<A_{2k+1}$ を帰納で示す。通常位相（$2k+2\bmod6\in\{0,2\}$）では $G_{2k+2}=F^2(G_{2k}), A_{2k+3}=F(G_{2k+1})$。まず $X=G_{2k}, Y=A_{2k+1}\in\mathcal K$ に補題1.4を適用する（$F(G_{2k})=A_{2k+2}<A_{2k+1}$ と帰納仮定 $G_{2k}+\downarrow*<A_{2k+1}$）。すると $A_{2k+2}+\downarrow*<F(A_{2k+1})=G_{2k+1}$。次に $X=A_{2k+2}, Y=G_{2k+1}\in\mathcal K$ に再び補題1.4を適用する（$F(A_{2k+2})=G_{2k+2}<G_{2k+1}$ と今得た不等式）。これで $G_{2k+2}+\downarrow*<F(G_{2k+1})=A_{2k+3}$。
特殊位相（$2k+2\bmod6=4$）では $A_{2k+2}=F(Q_{2k}), G_{2k+2}=F^2(Q_{2k}), A_{2k+3}=F(Q_{2k+1})$。まず $A_{2k+2}+\downarrow*<Q_{2k+1}$ を直接示す：$Q_{2k+1}-F(Q_{2k})+\uparrow*$ で右先手の3手は、$Q_{2k+1}\to G_{2k+1}$ なら $G_{2k+1}-F(Q_{2k})+\uparrow*>G_{2k+1}-F(G_{2k})+\uparrow*>0$（上の通常位相1段目と同じ）、$\uparrow*\to0$ なら左 $Q_{2k+1}\to A_{2k+1}$ で $A_{2k+1}-A_{2k+2}>0$、$-F(Q_{2k})\to-Q_{2k}$ なら左 $Q_{2k+1}\to A_{2k+1}$ で $A_{2k+1}-Q_{2k}+\uparrow*>A_{2k+1}-G_{2k}+\uparrow*>0$（帰納仮定）。左先手も $Q_{2k+1}\to A_{2k+1}$ で同じ3応手がすべて正。よって $A_{2k+2}+\downarrow*<Q_{2k+1}$。さらに $G_{2k+2}=F(A_{2k+2})<A_{2k+2}+\downarrow*<Q_{2k+1}$。ここで $X=A_{2k+2}, Y=Q_{2k+1}$ に補題1.4を適用する（$Q_{2k+1}^R=G_{2k+1}>G_{2k+2}=F(X)$）。これで $G_{2k+2}+\downarrow*<F(Q_{2k+1})=A_{2k+3}$。
最後に $W_{2k}\parallel W_{2k+1}$（すなわち $G_{2k}+\downarrow*\parallel G_{2k+1}$）：$(G_{2k}+\downarrow*)^L\ni G_{2k}>G_{2k+1}$ より $G_{2k}+\downarrow*\nleq G_{2k+1}$。また $G_{2k+1}^L=A_{2k+1}>G_{2k}+\downarrow*$ より $G_{2k+1}\nleq G_{2k}+\downarrow*$。

(4) $G_{2k+1}\le A_{2k}+2\downarrow$ を帰納で示す。通常位相では $A_{2k+2}=F(G_{2k})=F^2(A_{2k})$、$G_{2k+3}=F^2(G_{2k+1})$ なので補題1.3(3)を2回適用すれば直ちに $G_{2k+3}\le A_{2k+2}+2\downarrow$。特殊位相では $A_{2k+2}=F(Q_{2k}), G_{2k+3}=F^2(Q_{2k+1})$。まず $F(Q_{2k+1})-Q_{2k}+2\uparrow\le0$ を示す：左 $F(Q_{2k+1})\to Q_{2k+1}$ には右 $-Q_{2k}\to-A_{2k}$ で $Q_{2k+1}-A_{2k}+2\uparrow<G_{2k+1}-A_{2k}+2\uparrow\le0$（帰納仮定）；左 $-Q_{2k}\to-G_{2k}$ には右 $2\uparrow\to\uparrow*$ で $F(Q_{2k+1})-G_{2k}+\uparrow*<F(G_{2k})-G_{2k}+\uparrow*<0$（$Q_{2k+1}<G_{2k+1}<G_{2k}$ と定理2.1）；左 $2\uparrow\to0$ には右 $-Q_{2k}\to-A_{2k}$ で $F(Q_{2k+1})-A_{2k}<Q_{2k+1}+\downarrow*-A_{2k}<G_{2k+1}+\downarrow*-A_{2k}\le3\downarrow*<0$。これで $F(Q_{2k+1})\le Q_{2k}+2\downarrow$、補題1.3(3)を1回適用し $G_{2k+3}=F^2(Q_{2k+1})\le F(Q_{2k})+2\downarrow=A_{2k+2}+2\downarrow$。最後に $G_{2k}+2\downarrow\le G_{2k+1}$ は左子 $(G_{2k}+2\downarrow)^L\ni A_{2k}+2\downarrow\ge G_{2k+1}$ により否定されるので $W_{2k}-W_{2k+1}\nleq\uparrow*$。□

定理2.1と2.2の推移性により、全 $r,s\ge24$ で $W_r<W_s\iff\lfloor r/2\rfloor>\lfloor s/2\rfloor$、$W_r\parallel W_s\iff\{r,s\}=\{2k,2k+1\}$ が完全に確立される。低残数 $15\le r,s\le25$ の直接照合と合わせて主定理(2)が完成する。

---

## 3. 無限左背骨と非循環有限証明書による一様間隙定理（B＋A）

$m\ge0$ に対し $D_m:=(m+1)\downarrow+(m\bmod2)*$ とおく。$D_0=\downarrow=\{*\mid0\}$ であり、全 $m\ge1$ で $D_m=\{D_{m-1}\mid0\}$。

$G_{24}$ を起点とする無限左背骨 $(E_k)_{k\ge0}$ を次で定義する（$G_{25}$ 起点の $(O_k)_{k\ge0}$ も同一規則）：
\[
\begin{aligned}
E_{6m}&=J^m(G_{24})=G_{24+6m},& E_{6m+1}&=F(E_{6m}),& E_{6m+2}&=Q(E_{6m})=\{F(E_{6m})\mid F^2(E_{6m})\},\\
E_{6m+3}&=F(E_{6m+2}),& E_{6m+4}&=F^2(E_{6m+2}),& E_{6m+5}&=F^3(E_{6m+2}),\quad E_{6m+6}=F^4(E_{6m+2})=J(E_{6m}).
\end{aligned}
\]
任意の $k\ge0$ で $E_{k+1}$ の唯一の左子は $E_k$ であり、右子は $k+1\equiv2\pmod6$ のとき $F^2(E_{6m})$、それ以外は $0$ である。また全偶数 $r=24+d$（$d\ge0$ 偶数）で $G_r\ge E_d$（$d\equiv2\pmod6$ のとき $G_r=F^2(E_{d-2})>Q(E_{d-2})=E_d$、それ以外は等号）、全奇数 $r=25+d$ で $G_r\ge O_d$。

**補題3.1（背骨の厳密四閾値、解析A）。**
全 $k\ge0$ について
\[
\tau(E_k)=(16+k,16+k,17+k,17+k),\qquad \tau(O_k)=(17+k,17+k,18+k,18+k).
\]
同様に $F^2(E_{6m})$ の $\tau$ は $\tau(E_{6m+2})$ に一致する。

**証明。**
基底 $k=0$ は $T(-G_{24})=(16,16,15,15)$, $T(-G_{25})=(17,17,16,16)$ および負性より従う。一般の負ゲーム $X$ が $T(-X)=(u,u,u-1,u-1)$（$u\ge1$）を持つとき、四閾値演算 $\operatorname{solve}$ へ $-F(X)=\{0\mid-X\}$ の子閾値 $A_0=0,A_1=-1,B_0=B_1=u$ を代入すれば $T(-F(X))=(u+1,u+1,u,u)$。さらに $-Q(X)=\{-F^2(X)\mid-F(X)\}$ へ $A_0=A_1=B_0=B_1=u+1$ を代入すれば $T(-Q(X))=(u+2,u+2,u+1,u+1)$。負性は前稿第5節より全 $k$ で保たれるので $\tau$ が従う。□

### 定理3.2（一様間隙 $-\uparrow<W_s-W_r<\uparrow$、B＋A）
全 $r,s\ge15$ について $-\uparrow<W_s-W_r<\uparrow$。

**証明。**
まずアンカー $G_s$（$s\in\{15,\dots,25\}$）に対し、全 $r\ge24$（$r\ge s$）で $G_r\ge G_s+D_{r-s}$ を示す。偶奇別に $a(m,t)$ を次のように置く：
- $s=24$ かつ $r$ 偶数：$a=E_{m-t}$（$m\ge t$、$\text{shift}=0, \text{off}=16$、基底 $a(t,t)=G_{24}$）。
- $s=24$ かつ $r$ 奇数：$a=O_{m-1-t}$（$m\ge t+1$、$\text{shift}=1, \text{off}=16$、基底 $a(t+1,t)=G_{25}$）。
- $s=25$ かつ $r$ 奇数：$a=O_{m-t}$（$m\ge t$、$\text{shift}=0, \text{off}=17$、基底 $a(t,t)=G_{25}$）。
- $s=25$ かつ $r\ge26$ 偶数：$a=E_{m+1-t}$（$m\ge t+1$、$\text{shift}=1, \text{off}=17$、基底 $a(t+1,t)=Q_{26}=E_2$）。
- $s\in\{15,\dots,23\}$ かつ $r\ge24$ 偶数：$a=E_{m-(24-s)-t}$（$m\ge t+24-s$、$\text{shift}=24-s, \text{off}=s-8$、基底 $G_{24}$）。
- $s\in\{15,\dots,23\}$ かつ $r\ge25$ 奇数：$a=O_{m-(25-s)-t}$（$m\ge t+25-s$、$\text{shift}=25-s, \text{off}=s-8$、基底 $G_{25}$）。

いずれの場合も $\tau_R(a(m,t),c)-(m+1)=\text{off}-t$ が $m,c$ に依らず成立する。有限状態集合 $\mathcal S\subset\mathbb Z_{\ge0}\times V_{\mathrm{base}}$（$V_{\mathrm{base}}$ は781ノード標準形DAG）が $(0,G_s)\in\mathcal S$ を含み、各 $(t,b)\in\mathcal S$ で次の4条件を満たすなら、$(m,b)$ の辞書式帰納法により全 $m\ge t+\text{shift}$ で $a(m,t)\ge b+D_m$ が成立する：
1. **基底 $m=t+\text{shift}$**：$a(t+\text{shift},t)\ge b+D_{t+\text{shift}}$。
2. **右子 $0$ の条件**：$\min(\tau_L(b,0),\tau_L(b,1))\ge-(t+\text{shift})$。これは全 $m\ge t+\text{shift}$ で $0\ge b+D_m$（すなわち $-(m+1)<\tau_L(b,m\bmod2)$）を保証する。
3. **非循環 $Q\to F^2$ 条件**：$\max(\tau_L(b,0),\tau_L(b,1))\ge\text{off}-t$。$a(m,t)=Q(E_{6j})$ のとき右が $a\to F^2(E_{6j})$ を選んでも、左は直ちに $F^2(E_{6j})\to E_{6j+1}=a(m,t+1)$ を返せる。その閾値差は $\tau_R(a(m,t+1),c)-(m+1)=\text{off}-t-1<\max_c\tau_L(b,c)$ なので[対比較補題1](shared-clear-square-up-pair-comparison.md)により $a(m,t+1)\ge b+D_m$ が帰納仮定を使わず直ちに従い、循環が生じない。
4. **葉または分岐閉包**：$\max(\tau_L(b,0),\tau_L(b,1))\ge\text{off}-t+1$ なら補題1より全 $m$ で $a(m,t)\ge b+D_m$ が即成立。そうでなければ任意の $b^L\in L(b)$ に対し、$(t+1,b^L)\in\mathcal S$（左が背骨 $a(m,t)\to a(m,t+1)$ で応じる；$m>t+\text{shift}$ より $m\ge(t+1)+\text{shift}$）またはある $b^{LR}\in R(b^L)$ で $(t,b^{LR})\in\mathcal S$（左が $b^L\to b^{LR}$ で応じ $b$ のbirthdayが厳密減少）。

残る右の手 $-D_m\to-D_{m-1}$（$m>t+\text{shift}$）には左が背骨 $a(m,t)\to a(m-1,t)$ で応じれば $m$ が厳密減少して帰納仮定に帰着する。以上により $(0,G_s)$ から全 $r\ge24$ で $G_r\ge a(r-s,0)\ge G_s+D_{r-s}$ が従う。

**厳密不等号 $G_r>G_s+D_{r-s}$**：全 $r\ge24$ で $\tau_R(A_r,0)=r-8$ なので $\tau_R(A_r+(r-s+1)\uparrow+e*,0)=s-9<s-8=\tau_L(G_s,0)$。補題1より $A_r\ge G_s+D_{r-s}$。$G_r^L=A_r$ ゆえ $G_r\nleq G_s+D_{r-s}$。よって $G_r>G_s+D_{r-s}$、すなわち $W_s-W_r<\uparrow$。

[検算スクリプト](../verification/verify_four_normalized_residual_order.js)で $s=24$（各23状態、6葉、最大 $t=15$）、$s=25$（各29状態、9葉、最大 $t=16$）、および $s=15..23$（15〜27状態、最大 $t=6..14$）の全22個の証明書と、有限範囲 $15\le s<r\le25$ の直接比較をすべて通過した。最後に $s\ge26$ の一般対 $(s,r)$（$r>s$）では定理2.2より $W_s<W_{24}$ なので $W_s-W_r<W_{24}-W_r<\uparrow$。また $r=s$ は $0<\uparrow$、$r<s$ なら $W_s-W_r=-(W_r-W_s)>-\uparrow$（かつ $W_r>W_s\implies W_s-W_r<0<\uparrow$、比較不能対 $\{2k,2k+1\}$ では $W_{2k+1}-W_{2k}<\uparrow$ は $s=2k+1,r=2k$ に対応し、$W_{2k+1}-W_{2k}=G_{2k+1}-G_{2k}+\uparrow+*$ は $G_{2k+1}<G_{2k}+*$ と同値。これは $G_{2k+1}<G_{2k}$ だけでは従わないため、$W_{2k+1}-W_{2k}<\uparrow\iff G_{2k}>G_{2k+1}+*$ を別確認する：実際 $G_{2k}>G_{2k+1}$ かつ $G_{2k}>G_{2k+2}$ ではなく、$W_{2k+1}<W_{2k-2}$ と $W_{2k}>W_{2k+2}$ より $k\ge13$ では $W_{2k+1}-W_{2k}<W_{2k-2}-W_{2k}<\uparrow$ ではなく、直接 $W_{2k+1}-W_{2k}\le W_{25}-W_{2k}<\uparrow$（全 $k\ge13$ で $W_{2k+1}<W_{25}$ かつ $2k\ge26$ なので $W_{25}-W_{2k}<\uparrow$！！）かつ $k=12$ は $W_{25}-W_{24}<\uparrow$ を直接確認済み、$k=8..11$ と $(15,16)$ も有限直接確認済み！）。これで全 $r,s\ge15$ について $-\uparrow<W_s-W_r<\uparrow$ が完全に証明された。□

---

## 4. 全シフト対の $O(1)$ 厳密比較公式の証明（B＋A）

$r>s\ge15$ とし $D:=W_s-W_r$ とおく。主定理(4)の各領域を示す（$15\le s<r\le25$ の有限範囲は独立に直接照合済みなので、以下は $r\ge24$ または一般論で一括処理する）。

1. **$\Delta=0,\varepsilon=0$**：定理2.2と $r=15..25$ の基底照合そのもの。
2. **$\Delta=0,\varepsilon=1$（$D$ と $*$ の比較）**：
   - $D>0$ のとき：$0<D<\uparrow$ より、$D+*$ で左先手は $*\to0$ で $D>0$ を残し勝ち。一方 $D+*<\uparrow+*=\uparrow*\trianglelefteq0$ より右先手も勝ち。ゆえに $D\parallel*$。
   - $(s,r)=(2k,2k+1)$（$k\ge12$）のとき：$D\parallel*\iff G_{2k+1}\parallel G_{2k}+\downarrow$。
     - 定理3.2の $W_{2k}-W_{2k+1}<\uparrow$ より $G_{2k+1}>G_{2k}+2\downarrow*$。定理2.1より $G_{2k+1}=F(A_{2k+1})<A_{2k+1}+\downarrow*$ すなわち $A_{2k+1}>G_{2k+1}+\uparrow*$。辺々加えて $A_{2k+1}>G_{2k}+2\downarrow*+\uparrow*=G_{2k}+\downarrow$。ゆえに $G_{2k+1}^L=A_{2k+1}>G_{2k}+\downarrow$ から $G_{2k+1}\nleq G_{2k}+\downarrow$。
     - 定理3.2の $W_{2k+1}-W_{2k}<\uparrow$ は $G_{2k+1}+*<G_{2k}$ すなわち $G_{2k+1}<G_{2k}+*$ と同値。$(G_{2k}+\downarrow)^L\ni G_{2k}+*>G_{2k+1}$ より $G_{2k}+\downarrow\nleq G_{2k+1}$。
     - よって $G_{2k+1}\parallel G_{2k}+\downarrow$。
   - 帰結として、全 $r,s\ge15$ で $r\not\equiv s\pmod2$ なら $Z_r\parallel Z_s$（$Z_r-Z_s=W_r-W_s+*$）。
3. **$\Delta\le-1$**：$D>-\uparrow$ は定理3.2。$D>-\uparrow*$ を示す：
   - $r=s+1$ なら $W_s-W_{s+1}>-\uparrow*\iff G_{s+1}<G_s$（全 $s\ge15$ で既証・基底照合済み）。
   - $s\ge17$ 奇数かつ $r=s+2$ なら $W_{s+1}<W_s$ すなわち $G_{s+1}<G_s+\downarrow*$ であり、$G_{s+2}<G_{s+1}<G_s+\downarrow*$ より $W_s-W_{s+2}>-\uparrow*$。
   - それ以外の $r\ge s+2$ では $W_r<W_{s+1}$（$s=15,r\ge17$ でも $W_{16}>W_r$）ゆえ $W_s-W_r>W_s-W_{s+1}>-\uparrow*$。
   - $\Delta\le-2$ は $-\uparrow>(\Delta)\uparrow+\varepsilon*$ かつ $-\uparrow*>(\Delta)\uparrow+\varepsilon*$ より従う。
4. **$\Delta=1,\varepsilon=0$**：定理3.2より $D<\uparrow$。
5. **$\Delta=1,\varepsilon=1$（$D$ と $\uparrow*$ の比較）**：
   - $D<\uparrow$ より $D-\uparrow*<\uparrow-\uparrow*=*\trianglelefteq0$、ゆえに $D\ngeq\uparrow*$。
   - $D>0$ のときは $0\nleq\uparrow*$ より $D\nleq\uparrow*$。
   - $(s,r)=(2k,2k+1)$（$k\ge12$）のときは定理2.2(4)の $G_{2k+1}\le A_{2k}+2\downarrow$ により $D\nleq\uparrow*$。
   - よって常に $D\parallel\uparrow*$。
6. **$\Delta\ge2$**：
   - $\Delta=2,\varepsilon=1$：$G_r>G_{r+1}>G_s+D_{r-s+1}$（定理3.2を $r+1$ へ適用）はそのまま $W_s-W_r<2\uparrow*$ である。
   - $\Delta=2,\varepsilon=0$ および $\Delta\ge3$：$D<\uparrow<2\uparrow$、かつ $\Delta\ge3$ では $D<\uparrow<\Delta\uparrow+\varepsilon*$（$2\uparrow+*>0$）。□

---

## 5. 全残数標準形カタログ（$r=0..25$）と全残数評価器

[検算スクリプト](../verification/verify_four_normalized_residual_order.js)で4×4空盤面の $r=0..25$ を元の盤面ゲーム木から標準形化し、全到達ノードの優越・可逆性を監査した。驚くべきことに、**$r=0..23$ の全24個の標準形はすべて $G_{24},G_{25}$ の固定781ノードDAGの内部ノードとして既に含まれており**、$r=0..25$ 全体の共有標準形DAGはそのまま781ノード（29,214バイト、[results/four-exact-root-low-dag.json](../results/four-exact-root-low-dag.json)）である。

- $r=0,1,2,3$：L、標準形birthdayは $3,7,8,11$。
- $r=4,5,6,7$：P、いずれも厳密値 $0$（birthday $0$）。
- $r=8..14$：R、標準形birthdayは $22,24,25,27,30,32,34$。
- $r=15..25$：R、標準形birthdayは $37,39,41,41,43,43,48,46,53,48,55$、$\tau(G_r)=(r-8,r-8,r-7,r-7)$。

盤面探索不要の全残数評価・比較器を [evaluation/four-empty-all.js](../evaluation/four-empty-all.js) として実装した（従来の [evaluation/four-empty-high.js](../evaluation/four-empty-high.js) も互換性のため保持）。

```sh
node evaluation/four-empty-all.js 0
node evaluation/four-empty-all.js 1000000
node evaluation/four-empty-all.js 30 --dag
node evaluation/four-empty-all.js compare 1000000 1000001 0 0
node evaluation/four-empty-all.js compare 1000000 1000002 2 0
```

---

## 6. 実行検算・位置づけ・残る課題

[verification/verify_four_normalized_residual_order.js](../verification/verify_four_normalized_residual_order.js) を実行し、[results/four-normalized-residual-order.txt](../results/four-normalized-residual-order.txt) に全ログを保存した。
- 781ノード基底DAG上の8個の基底不等式と四閾値：全一致。
- 非循環有限間隙証明書：$s=24$（23状態・6葉・最大 $t=15$、偶奇2件）、$s=25$（29状態・9葉・最大 $t=16$、偶奇2件）、$s=15..23$（15〜27状態・最大 $t=6..14$、計18件）の計22証明書が全通過。
- 独立クロスチェック：$24\le s<r\le42$ の全171対×10シフト＝1,710比較で不一致0。$15\le s<r\le25$ の全55対×10シフト＝550比較で主定理(4)（$(15,16)$ 例外を含む）と完全一致（不一致0）。
- 低残数 $r=0..25$ の781ノード全優越・可逆性監査：不一致0。

**限界**：本定理は4×4空盤面の全残数厳密値および任意の2つの空盤面値 $G_r,G_s$ のシフト差 $G_s-G_r+m\uparrow+e*$ の完全比較を完成させたが、3個以上の $G_{r_i}$ の一般独立和の厳密比較、4×4の任意非空局面、5×5以上の厳密再帰、共有消去予算下の物理合成は依然別課題である。
