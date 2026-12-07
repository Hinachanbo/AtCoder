# Python (PyPy) 競技プログラミング用ライブラリ

AtCoder の黄色〜橙色の問題までを対象にしたライブラリ集。使い方の詳細は各ディレクトリの `README.md` にある。

## 使い方

- **必要なファイルの中身を、提出コードにそのままコピペする。** 各ファイルは単独で動く（標準ライブラリのみ、ファイル間の import なし）。
- **提出は PyPy 3.11 を前提にしている。** 再帰は使わず、配列ベースで書いてある。CPython でも動くが、データ構造系は遅い。
- 添字は 0-indexed、区間は半開区間 `[l, r)` で統一している。
- 各ファイル先頭の docstring にも使い方がある。「使用例:」欄は、実戦で通した提出 URL を追記していくための欄。

## 一覧

| ディレクトリ | 本数 | 内容 |
|---|---|---|
| [`ds/`](ds/README.md) | 31 | データ構造 |
| [`graph/`](graph/README.md) | 17 | グラフ |
| [`tree/`](tree/README.md) | 9 | 木 |
| [`math/`](math/README.md) | 21 | 数学 |
| [`string/`](string/README.md) | 12 | 文字列 |
| [`dp/`](dp/README.md) | 6 | DP |
| [`misc/`](misc/README.md) | 8 | その他 |

合計 104 本。

### データ構造（[`ds/`](ds/README.md)）

| ファイル | 内容 |
|---|---|
| [`binary_trie.py`](ds/binary_trie.py) | Binary Trie |
| [`cartesian_tree.py`](ds/cartesian_tree.py) | Cartesian Tree |
| [`cht.py`](ds/cht.py) | Convex Hull Trick / Li Chao Tree |
| [`cumulative_sum_2d.py`](ds/cumulative_sum_2d.py) | 2次元累積和・2次元 imos |
| [`deque_swag.py`](ds/deque_swag.py) | 両端 SWAG |
| [`dual_segtree.py`](ds/dual_segtree.py) | 双対セグメント木 |
| [`dynamic_segtree.py`](ds/dynamic_segtree.py) | 動的セグメント木 |
| [`fenwick_tree.py`](ds/fenwick_tree.py) | Fenwick Tree (BIT) |
| [`fenwick_tree_2d.py`](ds/fenwick_tree_2d.py) | 2次元 Fenwick Tree |
| [`interval_set.py`](ds/interval_set.py) | 区間を set で管理 |
| [`lazy_segtree.py`](ds/lazy_segtree.py) | 遅延評価セグメント木 |
| [`linked_list.py`](ds/linked_list.py) | 双方向連結リスト |
| [`meldable_heap.py`](ds/meldable_heap.py) | マージ可能ヒープ |
| [`mo.py`](ds/mo.py) | Mo's algorithm |
| [`offline_rectangle.py`](ds/offline_rectangle.py) | オフライン矩形クエリ |
| [`partially_persistent_union_find.py`](ds/partially_persistent_union_find.py) | 部分永続 Union-Find |
| [`persistent_segtree.py`](ds/persistent_segtree.py) | 永続セグメント木 |
| [`range_tree.py`](ds/range_tree.py) | 領域木（BIT on BIT） |
| [`removable_heap.py`](ds/removable_heap.py) | 削除可能ヒープ・両端優先度付きキュー |
| [`rollback_union_find.py`](ds/rollback_union_find.py) | undo 付き Union-Find・オフライン動的連結性 |
| [`segtree.py`](ds/segtree.py) | セグメント木 |
| [`segtree_beats.py`](ds/segtree_beats.py) | Segment Tree Beats |
| [`slope_trick.py`](ds/slope_trick.py) | Slope Trick |
| [`sorted_multiset.py`](ds/sorted_multiset.py) | 順序付き多重集合・順序付き集合 |
| [`sparse_table.py`](ds/sparse_table.py) | Sparse Table / Disjoint Sparse Table |
| [`sqrt_decomposition.py`](ds/sqrt_decomposition.py) | 平方分割（雛形） |
| [`swag.py`](ds/swag.py) | Sliding Window Aggregation・スライド最小値 |
| [`treap.py`](ds/treap.py) | 暗黙キー Treap |
| [`union_find.py`](ds/union_find.py) | Union-Find |
| [`wavelet_matrix.py`](ds/wavelet_matrix.py) | Wavelet Matrix |
| [`weighted_union_find.py`](ds/weighted_union_find.py) | 重み（ポテンシャル）付き Union-Find |

### グラフ（[`graph/`](graph/README.md)）

| ファイル | 内容 |
|---|---|
| [`bellman_ford.py`](graph/bellman_ford.py) | Bellman-Ford 法 |
| [`bipartite_check.py`](graph/bipartite_check.py) | 二部グラフ判定・補グラフ BFS |
| [`bipartite_matching.py`](graph/bipartite_matching.py) | 二部グラフの最大マッチング |
| [`cycle_detection.py`](graph/cycle_detection.py) | 閉路検出・Functional Graph |
| [`dijkstra.py`](graph/dijkstra.py) | Dijkstra 法・01-BFS |
| [`doubling.py`](graph/doubling.py) | ダブリング |
| [`euler_trail.py`](graph/euler_trail.py) | オイラー路・オイラー閉路 |
| [`kruskal.py`](graph/kruskal.py) | 最小全域木 |
| [`lowlink.py`](graph/lowlink.py) | 橋・関節点・二辺連結成分・Block-Cut Tree |
| [`matrix_tree.py`](graph/matrix_tree.py) | 行列木定理 |
| [`max_flow.py`](graph/max_flow.py) | 最大流（Dinic） |
| [`min_cost_flow.py`](graph/min_cost_flow.py) | 最小費用流 |
| [`min_cut_model.py`](graph/min_cut_model.py) | 最小カットのモデル化（燃やす埋める・流量下限） |
| [`scc.py`](graph/scc.py) | 強連結成分分解 |
| [`topological_sort.py`](graph/topological_sort.py) | トポロジカルソート |
| [`two_sat.py`](graph/two_sat.py) | 2-SAT |
| [`warshall_floyd.py`](graph/warshall_floyd.py) | Warshall-Floyd 法 |

### 木（[`tree/`](tree/README.md)）

| ファイル | 内容 |
|---|---|
| [`auxiliary_tree.py`](tree/auxiliary_tree.py) | 補助木（Virtual Tree） |
| [`centroid_decomposition.py`](tree/centroid_decomposition.py) | 重心分解 |
| [`dsu_on_tree.py`](tree/dsu_on_tree.py) | DSU on Tree（Sack） |
| [`euler_tour.py`](tree/euler_tour.py) | オイラーツアー |
| [`hld.py`](tree/hld.py) | HL分解 |
| [`lca.py`](tree/lca.py) | 最小共通祖先（ダブリング） |
| [`rerooting.py`](tree/rerooting.py) | 全方位木DP |
| [`tree_diameter.py`](tree/tree_diameter.py) | 木の直径 |
| [`tree_hash.py`](tree/tree_hash.py) | 木の同型ハッシュ |

### 数学（[`math/`](math/README.md)）

| ファイル | 内容 |
|---|---|
| [`arbitrary_mod_binomial.py`](math/arbitrary_mod_binomial.py) | 任意 mod の二項係数 |
| [`berlekamp_massey.py`](math/berlekamp_massey.py) | 線形漸化式の推定 |
| [`bitwise_convolution.py`](math/bitwise_convolution.py) | ビット演算の畳み込み |
| [`bostan_mori.py`](math/bostan_mori.py) | 線形漸化式の第 N 項 |
| [`combination.py`](math/combination.py) | 二項係数（階乗テーブル） |
| [`convolution.py`](math/convolution.py) | 畳み込み（NTT） |
| [`counting_sequences.py`](math/counting_sequences.py) | 数え上げの数列 |
| [`fast_factorize.py`](math/fast_factorize.py) | 高速素数判定・素因数分解 |
| [`fps.py`](math/fps.py) | 形式的冪級数（FPS） |
| [`int_util.py`](math/int_util.py) | 整数の小道具 |
| [`lagrange_interpolation.py`](math/lagrange_interpolation.py) | ラグランジュ補間 |
| [`matrix.py`](math/matrix.py) | 行列（mod p） |
| [`mod_arith.py`](math/mod_arith.py) | 離散対数・平方根・原始根 |
| [`monotone_minima.py`](math/monotone_minima.py) | Monotone Minima と DP 高速化 |
| [`number_theory.py`](math/number_theory.py) | 整数論の小物 |
| [`poly_extra.py`](math/poly_extra.py) | 多項式の追加機能 |
| [`prime.py`](math/prime.py) | 素数（篩・素因数分解・約数） |
| [`prime_count.py`](math/prime_count.py) | 素数の個数・乗法的関数の和 |
| [`set_power_series.py`](math/set_power_series.py) | 集合冪級数 |
| [`xor_basis.py`](math/xor_basis.py) | XOR 基底 |
| [`zeta_mobius.py`](math/zeta_mobius.py) | 高速ゼータ・メビウス変換 |

### 文字列（[`string/`](string/README.md)）

| ファイル | 内容 |
|---|---|
| [`aho_corasick.py`](string/aho_corasick.py) | Aho-Corasick |
| [`lcp_query.py`](string/lcp_query.py) | 任意の2接尾辞の LCP・部分文字列比較 |
| [`lyndon.py`](string/lyndon.py) | Lyndon 分解・最小巡回シフト |
| [`manacher.py`](string/manacher.py) | Manacher（回文半径） |
| [`palindromic_tree.py`](string/palindromic_tree.py) | 回文木 |
| [`rolling_hash.py`](string/rolling_hash.py) | ローリングハッシュ |
| [`run_length.py`](string/run_length.py) | ランレングス圧縮 |
| [`suffix_array.py`](string/suffix_array.py) | Suffix Array（SA-IS）・LCP 配列 |
| [`suffix_automaton.py`](string/suffix_automaton.py) | Suffix Automaton |
| [`trie.py`](string/trie.py) | Trie 木 |
| [`wildcard_matching.py`](string/wildcard_matching.py) | ワイルドカードマッチング |
| [`z_algorithm.py`](string/z_algorithm.py) | Z algorithm / KMP |

### DP（[`dp/`](dp/README.md)）

| ファイル | 内容 |
|---|---|
| [`alien_dp.py`](dp/alien_dp.py) | Alien DP（ラグランジュ緩和） |
| [`digit_dp.py`](dp/digit_dp.py) | 桁DP |
| [`garsia_wachs.py`](dp/garsia_wachs.py) | Garsia-Wachs（隣接併合の最小コスト） |
| [`knuth_optimization.py`](dp/knuth_optimization.py) | Knuth-Yao の高速化 |
| [`lcs.py`](dp/lcs.py) | LCS（最長共通部分列） |
| [`lis.py`](dp/lis.py) | LIS（最長増加部分列） |

### その他（[`misc/`](misc/README.md)）

| ファイル | 内容 |
|---|---|
| [`bit_dp.py`](misc/bit_dp.py) | bit 全探索・bitDP の道具 |
| [`bootstrap.py`](misc/bootstrap.py) | 再帰を非再帰で動かすデコレータ |
| [`compress.py`](misc/compress.py) | 座標圧縮 |
| [`geometry.py`](misc/geometry.py) | 整数幾何 |
| [`grid.py`](misc/grid.py) | グリッド |
| [`parallel_binary_search.py`](misc/parallel_binary_search.py) | 並列二分探索 |
| [`stress_test.py`](misc/stress_test.py) | ストレステスト |
| [`template.py`](misc/template.py) | 提出テンプレート |

## テスト

`tests/` に、各ライブラリを愚直解と乱数で比較するテストがある。ライブラリを書き換えたら実行する。

```sh
python3 py/tests/run_all.py            # 全テスト（1分弱）
python3 py/tests/run_all.py segtree    # 名前に segtree を含むテストだけ
```

CPython 3.13 と PyPy 3.11 の両方で通ることを確認している。

## 速度計測

最大サイズでの実行時間を PyPy で測る。

```sh
pypy3 py/tests/bench.py                # 全部
pypy3 py/tests/bench.py fps            # 名前に fps を含むものだけ
```

PyPy は AtCoder と同じ 3.11 系を使うこと（Ubuntu 標準パッケージの `pypy3` は古い場合がある）。

## 速度の目安（PyPy 3.11）

N = Q = 2×10^5 で 2 秒を超える、または超えそうなもの。制限時間が厳しい問題では注意する。

| ライブラリ | 規模 | 時間 |
|---|---|---|
| `ds/range_tree.py` | 加算・矩形和 各 2×10^5 回 | 約 9 秒 |
| `ds/treap.py` | 反転・区間積 各 2×10^5 回 | 約 8 秒 |
| `math/set_power_series.py`（`subset_convolution`、`sps_exp`） | n = 20 | 約 2.7 秒 |
| `ds/segtree_beats.py` | N = Q = 2×10^5 | 約 2.1 秒 |
| `ds/offline_rectangle.py`（`PointAddRectangleSum`） | 加算 10^5 + クエリ 10^5 | 約 1.7 秒 |

それ以外の主要なライブラリは、同じ規模で 1.6 秒以内に収まっている（`tests/bench.py` で確認できる）。
