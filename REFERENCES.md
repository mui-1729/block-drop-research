# 参考文献・関連研究

最終確認日：2026-12-11

本ファイルは、本研究のゲームと関連する既存研究・数学的手法を整理した参考文献一覧である。**以下の文献は、本研究の全ルールと一致する先行研究として挙げるものではない。** 各文献について、共通点と相違点を明記する。これらをもって本研究の新規性が確定したと主張するものでもない。

## 1. 2人対戦・落下配置に近い研究

### [1] 2人対戦のPacking Game

Oliver Korten, “On the Complexity of 2-Player Packing Games,” arXiv:1911.07793, 2019.

- 論文：<https://arxiv.org/abs/1911.07793>
- 内容：箱の中に多面体を交互に配置する2人ゲームを扱う。2つ目のモデルでは、あらかじめ定められた順番の多面体を盤面上部から落とし、既存のピースに接触するまで落下させる。合法手がなくなった側が負ける。完全情報下の勝敗判定についてPSPACE完全性を示す。
- 本研究との共通点：2人交互着手、重力による落下配置、置けなくなった側の敗北。
- 相違点：落とすピースの順番は入力で固定される。少なくとも本論文のモデルには、本研究の「左右で選べるブロックが異なる」「4マス以上の連続占有による消去」「共有された有限回数の消去上限」という組合せはない。
- 位置づけ：落下配置を伴う2人ゲームの最も近い基礎的な比較対象の一つ。

## 2. 配置と消去を組み合わせた組合せゲーム

### [2] Blippers and Flippers

Parth Sarda, Akshat Patodia, with Urban Larsson, “Analysis of Blippers and Flippers: 2 loopy placement games with elimination mechanics,” International Conference on Combinatorial Game Theory in Japan, 2026年3月19–22日、講演概要.

- 講演概要：<https://deguchikikaku.sakura.ne.jp/abstracts/>
- 内容：有限格子上で2人が交互に石を置き、同色の隣接関係に応じて石が消える2つのゲームを扱う。局面によって無限プレイが生じる loopy game であり、組合せゲーム理論の値や outcome class を解析する。
- 本研究との共通点：2人交互の配置ゲームであり、配置後にルールに従って駒が消える。消去を含むゲームを組合せゲーム理論で解析する点が近い。
- 相違点：消去条件は同色石の局所的な隣接関係に基づく。本研究は縦横の4連以上を消し、消去回数に有限の共有上限を設ける。また、本研究は有限盤面・有限消去上限の通常プレイを対象とし、同講演の loopy game とはゲームの有限性が異なる。
- 注意：これは確認できた学会の講演概要であり、査読付き論文としての出版を確認したものではない。

### [3] Placement Game の局面数・多項式プロファイル

Jason I. Brown, Danielle Cox, Andrew H. Hoefel, Neil McKay, Rebecca Milley, Richard J. Nowakowski, and Angela A. Siegel, “A Note on Polynomial Profiles of Placement Games,” in *Games of No Chance 5*, MSRI Publications, Vol. 70, pp. 243–258, 2019. DOI: <https://doi.org/10.1017/9781108641999.009>

- 本文PDF：<https://library.slmath.org/books/Book70/files/1008.pdf>
- 出版社ページ：<https://www.cambridge.org/core/books/abs/games-of-no-chance-5/note-on-polynomial-profiles-of-placement-games/FA9FE798010085B10A4C131D70BD6BB1>
- 内容：配置ゲームの異なる局面数を多項式で表現し、関連グラフの独立集合多項式との対応などを調べる。
- 本研究との共通点：盤面上の配置局面を数学的対象として表し、局面構造や局面数を解析する。
- 相違点：同論文の placement game の定義では、いったん置いた駒は盤面に残り、移動・除去されない。本研究では消去と落下後の詰め直しが起きるため、同論文の枠組みをそのまま適用できるわけではない。
- 位置づけ：配置ゲームの形式化・局面構造の整理に関する基礎資料。

## 3. ベクトル状態・不偏ゲームの数学的手法

### [4] Proper Nim と Sprague–Grundy 関数

Endre Boros, Vladimir Gurvich, Nhan Bao Ho, and Kazuhisa Makino, “On the Sprague–Grundy Function of Extensions of Proper Nim,” *International Journal of Game Theory*, Vol. 50, No. 3, pp. 635–654, 2021. DOI: <https://doi.org/10.1007/s00182-020-00707-3>

- 出版社 DOI：<https://doi.org/10.1007/s00182-020-00707-3>
- 著者機関の書誌情報：<https://www.researchwithrutgers.org/en/publications/on-the-spraguegrundy-function-of-extensions-of-proper-nim/>
- 内容：複数の山を持つ Proper Nim と、その選択的合成ゲームの Sprague–Grundy 関数を解析する。複数座標を同時に減らす操作を含み、山の数が3以上の場合の公式などを扱う。
- 本研究との共通点：複数の整数座標からなる状態表現と、複数座標に作用する着手を数学的に解析する。
- 相違点：Proper Nim は不偏な山取りゲームであり、落下位置・隣接列間の依存・消去・左右非対称な着手を持たない。本研究の非不偏版に Sprague–Grundy 理論を直接適用できるという意味ではない。
- 位置づけ：特に不偏版や、列高さベクトルの抽象化を検討する際の理論的参考資料。

## 4. 落下ブロックと消去規則の計算量研究

### [5] Generalized Puyo Puyo

Hiroshi Eto, Hironori Kiya, and Hirotaka Ono, “Hardness Results on Generalized Puyo Puyo,” *Journal of Information Processing*, Vol. 33, pp. 1077–1091, 2025. DOI: <https://doi.org/10.2197/ipsjjip.33.1077>

- J-STAGE：<https://www.jstage.jst.go.jp/article/ipsjjip/33/0/33_1077/_article>
- 内容：盤面サイズや色数を一般化し、落下列があらかじめ与えられる Puyo Puyo 型パズルについて、最長消去連鎖や全消し可能性などの計算量を解析する。
- 本研究との共通点：落下ブロックと、一定条件を満たした駒・マスの消去を扱う。
- 相違点：与えられた落下列に対する1人用の計算問題であり、2人の最適プレイによる勝敗分類ではない。消去条件も本研究の縦横4連以上とは異なる。
- 位置づけ：消去規則を持つ落下ブロックゲームの計算量に関する比較対象。

### [6] Tetris Is Hard with Just One Piece Type

MIT Hardness Group, Josh Brunner, Erik D. Demaine, Della Hendrickson, and Jeffery Li, “Tetris Is Hard with Just One Piece Type,” in *13th International Conference on Fun with Algorithms (FUN 2026)*, Leibniz International Proceedings in Informatics, Vol. 366, pp. 32:1–32:22, 2026. DOI: <https://doi.org/10.4230/LIPIcs.FUN.2026.32>

- 出版元・論文ページ：<https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FUN.2026.32>
- 内容：使用するピースの種類を制限した Tetris の消去・生存問題について計算量を解析し、特定の回転規則の下でNP困難性を示す。
- 本研究との共通点：落下ブロック、盤面の充填、消去・生存条件を数学的に解析する。
- 相違点：1人用で、ピース列が入力として与えられる問題である。2人対戦の必勝戦略や、左右非対称な着手は扱わない。
- 位置づけ：落下ブロックゲームの理論計算量に関する近年の研究。

## 5. 本研究との対応・引用時の注意

| 本研究で扱う論点 | 参照候補 | 注意点 |
|---|---|---|
| 2人対戦・重力による落下配置 | [1] Korten | ピース列固定、消去なし |
| 配置と駒の消去を組み合わせたCGT | [2] Blippers and Flippers | 消去規則・有限性が異なる。講演概要 |
| 配置ゲームの局面構造 | [3] Brown et al. | 原論文の placement game は駒を除去しない |
| ベクトル状態・不偏ゲームの値 | [4] Boros et al. | Nim系であり、盤面ゲームそのものではない |
| 落下ブロックの消去規則 | [5] Eto et al.、[6] MIT Hardness Group et al. | いずれも本研究とは異なる計算問題 |

### 新規性に関する留保

現時点で確認した上記文献の範囲では、本研究のルール全体（左右で異なる使用ブロック、重力落下、縦横4連以上の消去、共有された有限消去上限、通常プレイの2人対戦）と一致する文献は確認できていない。ただし、これは網羅的な先行研究調査を完了したという意味ではない。今後、引用文献・被引用文献・関連する学位論文や未公開プレプリントも追跡し、新規性の主張は慎重に行う。

## 6. 局面の文脈同値と商モノイド（評価代数の方法論）

- Aaron N. Siegel, “The Structure and Classification of Misère Quotients,” *Games of No Chance 4*. [出版社](https://www.cambridge.org/core/books/abs/games-of-no-chance-4/structure-and-classification-of-misere-quotients/E998F478A5C5C7E3F99A209D48D3C511)。
- 文脈中の勝敗で局面を同値類にまとめ、独立和を可換モノイドで表す研究。今回の[5元評価代数](proofs/width-two-evaluation-monoid.md)と方法論的に近い。ただし先行文献は主に不偏misèreプレイ（最後の着手者が負け）、本研究は非不偏normalプレイであり、misère商をそのまま適用したわけではない。一般的な商構成自体の新規性は主張しない。本ゲームの具体的な5元公式とその証明が今回の成果。文脈の範囲拡張と既存研究の詳細調査は継続課題。
