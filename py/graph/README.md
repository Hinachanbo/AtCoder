# グラフ（py/graph）

各ファイルはコピペで単独動作する（標準ライブラリのみ・非再帰）。コード例の `# -> 値` は実行結果。
頂点はすべて 0-indexed。到達不能を表す `INF` は `1 << 60`。

| ファイル | 内容 |
|---|---|
| [`bellman_ford.py`](#bellman_fordpy--bellman-ford-法) | Bellman-Ford 法 |
| [`bipartite_check.py`](#bipartite_checkpy--二部グラフ判定補グラフ-bfs) | 二部グラフ判定・補グラフ BFS |
| [`bipartite_matching.py`](#bipartite_matchingpy--二部グラフの最大マッチング) | 二部グラフの最大マッチング |
| [`cycle_detection.py`](#cycle_detectionpy--閉路検出functional-graph) | 閉路検出・Functional Graph |
| [`dijkstra.py`](#dijkstrapy--dijkstra-法01-bfs) | Dijkstra 法・01-BFS |
| [`doubling.py`](#doublingpy--ダブリング) | ダブリング |
| [`euler_trail.py`](#euler_trailpy--オイラー路オイラー閉路) | オイラー路・オイラー閉路 |
| [`kruskal.py`](#kruskalpy--最小全域木) | 最小全域木 |
| [`lowlink.py`](#lowlinkpy--橋関節点二辺連結成分block-cut-tree) | 橋・関節点・二辺連結成分・Block-Cut Tree |
| [`matrix_tree.py`](#matrix_treepy--行列木定理) | 行列木定理 |
| [`max_flow.py`](#max_flowpy--最大流dinic) | 最大流（Dinic） |
| [`min_cost_flow.py`](#min_cost_flowpy--最小費用流) | 最小費用流 |
| [`min_cut_model.py`](#min_cut_modelpy--最小カットのモデル化燃やす埋める流量下限) | 最小カットのモデル化（燃やす埋める・流量下限） |
| [`scc.py`](#sccpy--強連結成分分解) | 強連結成分分解 |
| [`topological_sort.py`](#topological_sortpy--トポロジカルソート) | トポロジカルソート |
| [`two_sat.py`](#two_satpy--2-sat) | 2-SAT |
| [`warshall_floyd.py`](#warshall_floydpy--warshall-floyd-法) | Warshall-Floyd 法 |

## bellman_ford.py — Bellman-Ford 法

負辺ありの単一始点最短路。負閉路の検出、「いくらでも小さくできる頂点」の判定に使う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `bellman_ford(n, edges, s)` | `dist` を返す | O(NM) |
| `has_negative_cycle(n, edges)` | グラフ全体のどこかに負閉路があるか | O(NM) |

入力は辺リスト `edges = [(u, v, 重み), ...]`（有向辺 u → v）。

```python
edges = [(0, 1, 4), (0, 2, 5), (1, 2, -2), (2, 3, 1)]
bellman_ford(4, edges, 0)  # -> [0, 4, 2, 3]

# 1 <-> 2 が負閉路。3 は負閉路を通らない。4 は到達不能
edges = [(0, 1, 1), (1, 2, -1), (2, 1, -1), (0, 3, 5)]
dist = bellman_ford(5, edges, 0)
dist[1] == -INF  # -> True
dist[3]  # -> 5
dist[4] == INF  # -> True
has_negative_cycle(5, edges)  # -> True
```

**注意**
- 到達不能は `INF`、負閉路を経由していくらでも小さくできる頂点は `-INF`。
- 最長路は重みを符号反転して使う。

## bipartite_check.py — 二部グラフ判定・補グラフ BFS

二部グラフの 2 彩色と、辺数が O(N²) になりうる補グラフ上の探索を元のグラフのサイズで行う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `bipartite_coloring(n, edges)` | 0/1 の彩色。二部グラフでなければ `None` | O(N+M) |
| `bipartite_components(n, edges)` | 連結成分ごとの (色0の頂点, 色1の頂点) | O(N+M) |
| `complement_bfs(n, g, s)` | 補グラフでの s からの最短距離（到達不能は -1） | O(N+M) |
| `complement_components(n, g)` | 補グラフの連結成分 | O(N+M) |

二部判定は辺リスト `[(u, v), ...]`、補グラフ系は元のグラフの隣接リスト `g[v] = [隣接頂点, ...]` を渡す。

```python
bipartite_coloring(4, [(0, 1), (1, 2), (2, 3)])  # -> [0, 1, 0, 1]
bipartite_coloring(3, [(0, 1), (1, 2), (2, 0)])  # -> None
bipartite_components(5, [(0, 1), (1, 2), (3, 4)])  # -> [([0, 2], [1]), ([3], [4])]

g = [[1], [0], [], []]          # 元のグラフは辺 0-1 だけ
complement_bfs(4, g, 0)  # -> [0, 2, 1, 1]
sorted(map(sorted, complement_components(4, g)))  # -> [[0, 1, 2, 3]]
```

**注意**
- 各連結成分で、番号が最小の頂点の色が 0 になる。
- `complement_bfs` に有向の隣接リストを渡すと「v → u の辺が無ければ進める」として扱う。

## bipartite_matching.py — 二部グラフの最大マッチング

Hopcroft-Karp。最大マッチングに加えて、最小頂点被覆・最大独立集合も復元できる。

| 操作 | 計算量 |
|---|---|
| `BipartiteMatching(L, R)` / `add_edge(l, r)` | O(1) |
| `solve()` 最大マッチングのサイズ | O(E√V) |
| `matching()` / `min_vertex_cover()` / `max_independent_set()` | O(V+E) |

左側 L 頂点・右側 R 頂点をそれぞれ 0-indexed で持つ。

```python
bm = BipartiteMatching(3, 2)
for l, r in [(0, 0), (1, 0), (1, 1), (2, 0)]:
    bm.add_edge(l, r)
bm.solve()  # -> 2
bm.matching()  # -> [(0, 0), (1, 1)]
bm.match_l  # -> [0, 1, -1]
bm.min_vertex_cover()  # -> ([1], [0])
bm.max_independent_set()  # -> ([0, 2], [1])
```

**注意**
- `min_vertex_cover` / `max_independent_set` は `solve()` の後に呼ぶ。戻り値は (左の頂点リスト, 右の頂点リスト)。
- |最大マッチング| = |最小頂点被覆| = L + R − |最大独立集合|。
- PyPy の目安: L = R = 1e5、M = 2e5 で約 0.4 秒。

## cycle_detection.py — 閉路検出・Functional Graph

有向／無向グラフから閉路を 1 つ取り出す。出次数 1 のグラフ（Functional Graph）の閉路分解もできる。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `find_cycle_directed(n, edges)` | (頂点列, 辺番号列) または `None` | O(N+M) |
| `find_cycle_undirected(n, edges)` | 同上（無向） | O(N+M) |
| `functional_graph(to)` | `(cycles, cycle_id, depth, root)` | O(N) |

閉路検出は辺リスト `[(u, v), ...]`、`functional_graph` は `to[v] = v の行き先`。

```python
find_cycle_directed(4, [(0, 1), (1, 2), (2, 3), (3, 1)])  # -> ([1, 2, 3], [1, 2, 3])
find_cycle_directed(3, [(0, 1), (1, 2), (0, 2)])  # -> None
find_cycle_undirected(4, [(0, 1), (1, 2), (2, 3), (3, 1)])  # -> ([1, 2, 3], [1, 2, 3])
find_cycle_undirected(3, [(0, 1), (0, 1)])  # -> ([0, 1], [0, 1])

cycles, cycle_id, depth, root = functional_graph([1, 2, 0, 0, 3])
cycles  # -> [[0, 1, 2]]
depth  # -> [0, 0, 0, 1, 2]
root  # -> [0, 1, 2, 0, 0]
```

**注意**
- 返る閉路は `vs[i] -(es[i])-> vs[i+1]`、最後は `vs[-1] -(es[-1])-> vs[0]`。頂点が重複しない単純閉路。
- 無向では多重辺（長さ 2）・自己ループ（長さ 1）も閉路として検出する。
- `depth[v]` は閉路に入るまでの歩数、`root[v]` は最初に着く閉路上の頂点。

## dijkstra.py — Dijkstra 法・01-BFS

非負重みの単一始点最短路。経路復元、多始点、重みが 0/1 のときの 01-BFS。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `dijkstra(n, adj, s)` | `dist` | O((N+M) log N) |
| `dijkstra_with_prev(n, adj, s)` | `(dist, prev)` | O((N+M) log N) |
| `restore_path(prev, t)` | 始点 → t の頂点列 | O(パス長) |
| `bfs01(n, adj, s)` | 重み 0/1 の最短路 | O(N+M) |

入力は隣接リスト `adj[v] = [(行き先, 重み), ...]`。

```python
n = 5
adj = [[] for _ in range(n)]
for u, v, w in [(0, 1, 2), (1, 2, 3), (0, 2, 10), (2, 3, 1)]:
    adj[u].append((v, w))
    adj[v].append((u, w))        # 無向なら両方向に入れる
dist = dijkstra(n, adj, 0)
dist[:4]  # -> [0, 2, 5, 6]
dist[4] == INF  # -> True
dijkstra(n, adj, [0, 3])[:4]  # -> [0, 2, 1, 0]

dist, prev = dijkstra_with_prev(n, adj, 0)
restore_path(prev, 3)  # -> [0, 1, 2, 3]

adj01 = [[(1, 1), (2, 0)], [(3, 0)], [(1, 0)], []]
bfs01(4, adj01, 0)  # -> [0, 0, 0, 0]
```

**注意**
- 重みは整数に限る（ヒープに `距離 * n + 頂点` の整数を積んでいるため）。
- 始点をリスト／タプルで渡すと多始点（すべて距離 0）。
- `restore_path` は t が到達可能であること。
- PyPy の目安: N = 2e5、M = 5e5（無向）で約 1.1 秒。

## doubling.py — ダブリング

各頂点の行き先が 1 つ決まっているとき、k 歩先（と道中の値の合成）を O(log K) で求める。

| 操作 | 計算量 |
|---|---|
| `Doubling(to, max_k, weight=None, op=None, e=0)` | O(N log K) |
| `jump(v, k)` k 歩先の頂点 | O(log K) |
| `jump_prod(v, k)` (k 歩先, 道中の weight の合成) | O(log K) |
| `max_jump(v, ok)` `ok(k 歩先)` が True となる最大の k と頂点 | O(log K) |

`to[v]` = v の 1 歩先、`weight[v]` = v から 1 歩進むときに得る値（既定の合成は和）。

```python
to = [1, 2, 3, 3]
db = Doubling(to, 10**18)
db.jump(0, 2)  # -> 2
db.jump(0, 10**18)  # -> 3

db = Doubling(to, 100, [5, 6, 7, 0])
db.jump_prod(0, 2)  # -> (2, 11)
db.max_jump(0, lambda v: v <= 2)  # -> (2, 2)

db = Doubling(to, 100, [5, 6, 7, 0], max, -1)   # 道中の最大値
db.jump_prod(0, 3)  # -> (3, 7)
```

**注意**
- 行き先の無い頂点は `to[v] = v` にしておく。
- `max_jump` の `ok` は「進むほど False になる」単調性が必要で、`ok(v)` は True であること。探索範囲は `max_k` ちょうどではなく `2^(max_k のビット長) − 1` まで。
- メモリは O(N log K)。`max_k` が 1e18 なら N × 60 要素になる。

## euler_trail.py — オイラー路・オイラー閉路

すべての辺をちょうど 1 回ずつ通る道を 1 つ求める（Hierholzer）。有向・無向の両対応。

| 関数 | 計算量 |
|---|---|
| `euler_trail(n, edges, directed=False, circuit=False, start=None)` | O(N+M) |

入力は辺リスト `[(u, v), ...]`。戻り値は (頂点列, 辺番号列)、存在しなければ `None`。

```python
euler_trail(4, [(0, 1), (1, 2), (2, 0), (2, 3)])  # -> ([2, 1, 0, 2, 3], [1, 0, 2, 3])
euler_trail(3, [(0, 1), (1, 2), (2, 0)], directed=True, circuit=True, start=1)  # -> ([1, 2, 0, 1], [1, 2, 0])
euler_trail(4, [(0, 1), (0, 2), (0, 3)])  # -> None
```

**注意**
- 頂点列の長さは M+1、辺番号列の長さは M。i 番目に `edges[辺番号列[i]]` を通って 頂点列[i] → 頂点列[i+1] に進む。
- `circuit=True` は閉路（始点 = 終点）に限る。`start` を指定して、そこから始まるものが無ければ `None`。
- 多重辺・自己ループ可。孤立点は無視される。辺が 0 本なら `([start または 0], [])`。

## kruskal.py — 最小全域木

Kruskal 法。採用した辺の番号も返す。

| 関数 | 計算量 |
|---|---|
| `kruskal(n, edges)` → (重みの合計, 採用した辺番号のリスト) | O(M log M) |

入力は辺リスト `[(u, v, 重み), ...]`（無向）。

```python
edges = [(0, 1, 1), (1, 2, 2), (0, 2, 3), (2, 3, 4)]
kruskal(4, edges)  # -> (7, [0, 1, 3])

cost, used = kruskal(4, [(0, 1, 5)])     # 非連結
len(used) < 4 - 1  # -> True
```

**注意**
- 非連結ならエラーにならず最小全域森を返す。連結かどうかは `len(used) == n - 1` で判定する。
- 最大全域木は重みを符号反転する。

## lowlink.py — 橋・関節点・二辺連結成分・Block-Cut Tree

無向グラフの LowLink。橋、関節点、二辺連結成分分解、二重頂点連結成分、Block-Cut Tree を求める。

| 操作 | 計算量 |
|---|---|
| `LowLink(n, edges)`（構築時に橋・関節点を計算） | O(N+M) |
| `two_edge_connected_components()` → (成分数, comp) | O(N+M) |
| `biconnected_components()` → ブロックごとの頂点リスト | O(N+M) |
| `block_cut_tree()` → (ブロック数 k, 隣接リスト) | O(N+M) |

入力は辺リスト `[(u, v), ...]`。属性は `bridges`（橋の辺番号）、`is_bridge[i]`、`articulations`、`is_articulation[v]`、`ord`、`low`。

```python
#  0 - 1
#   \ /
#    2 - 3 - 4
ll = LowLink(5, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4)])
sorted(ll.bridges)  # -> [3, 4]
sorted(ll.articulations)  # -> [2, 3]

k, comp = ll.two_edge_connected_components()
k  # -> 3
comp[0] == comp[1] == comp[2]  # -> True
sorted(map(sorted, ll.biconnected_components()))  # -> [[0, 1, 2], [2, 3], [3, 4]]

k, tree = ll.block_cut_tree()
k  # -> 3
[len(tree[v]) for v in range(5)]  # -> [1, 1, 2, 2, 1]
```

**注意**
- 多重辺・自己ループ・非連結に対応。
- 孤立点は単独で 1 ブロックとして返す。
- Block-Cut Tree は頂点 `0..n-1` が元の頂点、`n..n+k-1` がブロック。元の頂点 v が関節点 ⇔ `len(tree[v]) >= 2`。

## matrix_tree.py — 行列木定理

全域木の個数を行列式で数える。無向版と、根を指定する有向版。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `count_spanning_trees(n, edges, mod)` | 無向グラフの全域木の個数 | O(N³ log mod) |
| `count_directed_spanning_trees(n, edges, root, mod, to_root=False)` | root を根とする有向全域木の個数 | O(N³ log mod) |

入力は辺リスト `[(u, v), ...]` または重み付き `[(u, v, w), ...]`（w は多重度と考えてよい）。

```python
MOD = 998244353
k4 = [(i, j) for i in range(4) for j in range(i + 1, 4)]
count_spanning_trees(4, k4, MOD)  # -> 16
count_spanning_trees(3, [(0, 1)], MOD)  # -> 0
count_spanning_trees(2, [(0, 1, 5)], MOD)  # -> 5

de = [(0, 1), (0, 2), (1, 2)]
count_directed_spanning_trees(3, de, 0, MOD)  # -> 2
count_directed_spanning_trees(3, de, 2, MOD, to_root=True)  # -> 2
```

**注意**
- mod は素数でなくてよい（互除法で掃き出すため log が付く）。
- 多重辺は区別して数える。自己ループは無視。非連結なら 0、n = 1 なら 1。
- 有向版の既定は根から葉へ向かう外向き木。`to_root=True` で葉から根へ向かう内向き木。

## max_flow.py — 最大流（Dinic）

最大流と最小カットの復元。API は ACL に近い。

| 操作 | 計算量 |
|---|---|
| `MaxFlow(n)` / `add_edge(u, v, cap)` → 辺番号 | O(1) |
| `flow(s, t, limit=1 << 62)` | O(V²E)（実際はずっと速い） |
| `get_edge(i)` / `edges()` → (u, v, 容量, 流量) | O(1) / O(E) |
| `change_edge(i, cap, flow)` | O(1) |
| `min_cut(s)` → 残余グラフで s から到達可能かの bool リスト | O(V+E) |

```python
mf = MaxFlow(4)
for u, v, c in [(0, 1, 2), (0, 2, 1), (1, 2, 1), (1, 3, 1), (2, 3, 2)]:
    mf.add_edge(u, v, c)
mf.flow(0, 3)  # -> 3
mf.get_edge(0)  # -> (0, 1, 2, 2)
mf.min_cut(0)  # -> [True, False, False, False]
```

**注意**
- 辺は有向。無向辺は `add_edge(u, v, c)` と `add_edge(v, u, c)` の 2 本を張る。
- `min_cut` は `flow` の後に呼ぶ。True 側 → False 側の辺が最小カット。
- `flow` を複数回呼ぶと、残余グラフに追加で流した分だけを返す。
- PyPy の目安: 100×100 グリッド（約 4 万辺）で約 0.4 秒。

## min_cost_flow.py — 最小費用流

最短路反復法（ポテンシャル付き Dijkstra）。負コストの辺に対応。

| 操作 | 計算量 |
|---|---|
| `MinCostFlow(n)` / `add_edge(u, v, cap, cost)` → 辺番号 | O(1) |
| `flow(s, t, limit=1 << 62)` → (流量, 最小コスト) | O(F (V+E) log V) |
| `slope(s, t, limit=1 << 62)` → 折れ線 `[(流量, コスト), ...]` | 同上 |
| `get_edge(i)` / `edges()` → (u, v, 容量, 流量, コスト) | O(1) / O(E) |

```python
es = [(0, 1, 1, 1), (0, 2, 1, 2), (1, 3, 1, 1), (2, 3, 1, 1)]
mcf = MinCostFlow(4)
for u, v, cap, cost in es:
    mcf.add_edge(u, v, cap, cost)
mcf.flow(0, 3)  # -> (2, 5)
mcf.get_edge(0)  # -> (0, 1, 1, 1, 1)

mcf = MinCostFlow(4)
for u, v, cap, cost in es:
    mcf.add_edge(u, v, cap, cost)
mcf.slope(0, 3)  # -> [(0, 0), (1, 2), (2, 5)]
```

**注意**
- 負辺があると最初に Bellman-Ford（O(VE)）を回す。負閉路には対応していない。
- 「ちょうど流量 F」が必要なら `flow(s, t, F)` の戻り値の流量が F かを確認する。
- `slope` の折れ線は下に凸で先頭は `(0, 0)`。流量 f のコストは線形補間で求まる。
- PyPy の目安: V = 500、E = 5000、流量 250 で約 0.2 秒。

## min_cut_model.py — 最小カットのモデル化（燃やす埋める・流量下限）

`ProjectSelection` は 0/1 変数へのコスト・利得を追加していき、最小カットで最適値を求める。
`MaxFlowLowerBound` は各辺に流量の下限・上限を付けた最大流／循環流。どちらも Dinic 内蔵。

| `ProjectSelection` の操作 | 意味 |
|---|---|
| `add_cost(i, c0, c1)` / `add_gain(i, g0, g1)` | x_i = 0 / 1 のときのコスト / 利得（負も可） |
| `add_penalty(i, j, c)` | x_i = 1 かつ x_j = 0 ならコスト c（c ≥ 0） |
| `add_penalty_diff(i, j, c)` | x_i ≠ x_j ならコスト c（c ≥ 0） |
| `add_gain_all(vs, b, g)` | vs の変数がすべて b なら利得 g（g ≥ 0） |
| `forbid(i, j)` | 「x_i = 1 かつ x_j = 0」を禁止 |
| `min_cost()` / `max_gain()` / `assignment()` | 最小コスト / 最大利得 / 最適解の 0/1 リスト |

| `MaxFlowLowerBound` の操作 | 意味 |
|---|---|
| `add_edge(u, v, lower, upper)` → 辺番号 | lower ≤ 流量 ≤ upper |
| `max_flow(s, t)` | 最大流量。実行不能なら -1 |
| `feasible_circulation()` | 循環流が存在するか |
| `edge_flow(e)` | 辺 e の流量 |

```python
# 仕事0(利得10)には道具1(費用4)が必要、仕事2(利得3)には道具3(費用5)が必要
ps = ProjectSelection(4)
ps.add_gain(0, 0, 10)
ps.add_cost(1, 0, 4)
ps.add_gain(2, 0, 3)
ps.add_cost(3, 0, 5)
ps.forbid(0, 1)          # x0 = 1 かつ x1 = 0 を禁止
ps.forbid(2, 3)
ps.max_gain()  # -> 6
ps.assignment()  # -> [1, 1, 0, 0]

g = MaxFlowLowerBound(3)
e0 = g.add_edge(0, 1, 1, 3)
e1 = g.add_edge(1, 2, 0, 2)
g.max_flow(0, 2)  # -> 2
g.edge_flow(e0)  # -> 2

g = MaxFlowLowerBound(3)
g.add_edge(0, 1, 3, 3)
g.add_edge(1, 2, 0, 2)
g.max_flow(0, 2)  # -> -1
```

**注意**
- `ProjectSelection` で直接表せるのは「x_i = 1 かつ x_j = 0 で罰金」の形だけ。「両方 1 で罰金」「異なると利得」は、片側の変数の 0/1 の意味を反転させて直す。
- `forbid` を満たせないとき、`min_cost()` は INF（`1 << 60`）以上の値になる。
- `assignment()` は `min_cost()` / `max_gain()` の後に呼ぶ。
- `max_flow` と `feasible_circulation` は 1 インスタンスにつきどちらか 1 回だけ呼べる。

## scc.py — 強連結成分分解

Tarjan 法（非再帰）。成分番号がトポロジカル順になる。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `scc(n, adj)` | (成分数 k, comp) | O(N+M) |
| `scc_groups(n, adj)` | 成分ごとの頂点リスト（トポロジカル順） | O(N+M) |
| `scc_dag(n, adj)` | (k, comp, dag)。成分を 1 頂点に潰した DAG | O(N+M) |

入力は隣接リスト `adj[v] = [行き先, ...]`（有向）。

```python
adj = [[1], [2], [0, 3], [4], []]
scc(5, adj)  # -> (3, [0, 0, 0, 1, 2])
[sorted(g) for g in scc_groups(5, adj)]  # -> [[0, 1, 2], [3], [4]]
k, comp, dag = scc_dag(5, adj)
dag  # -> [[1], [2], []]
```

**注意**
- 辺 u → v があれば `comp[u] <= comp[v]`。`c = 0..k-1` の順に DAG 上の DP ができる。
- `dag` は多重辺・自己ループを除去済み。
- PyPy の目安: N = M = 5e5 で約 0.7 秒。

## topological_sort.py — トポロジカルソート

Kahn 法。辞書順最小の順序、順序の一意性判定も持つ。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `topological_sort(n, adj)` | 頂点の並び。閉路があれば `None` | O(N+M) |
| `topological_sort_lex_min(n, adj)` | 辞書順最小。閉路があれば `None` | O((N+M) log N) |
| `is_unique_topological_order(n, adj)` | 順序が一意か（閉路があれば False） | O(N+M) |

入力は隣接リスト `adj[v] = [行き先, ...]`（有向）。

```python
adj = [[3], [0], [0], []]            # 1 -> 0, 2 -> 0, 0 -> 3
topological_sort_lex_min(4, adj)  # -> [1, 2, 0, 3]
order = topological_sort(4, adj)
order.index(1) < order.index(0) < order.index(3)  # -> True
is_unique_topological_order(4, adj)  # -> False
is_unique_topological_order(3, [[1], [2], []])  # -> True
topological_sort(2, [[1], [0]])  # -> None
```

**注意**
- 戻り値が `None` かどうかで DAG 判定ができる。
- 順序が一意 ⇔ 全頂点を通るパスがある。

## two_sat.py — 2-SAT

「(x_i = f) または (x_j = g)」の形の条件をすべて満たす真偽値の割り当てを求める。SCC 内蔵。

| 操作 | 意味 |
|---|---|
| `TwoSAT(n)` | 変数 n 個 |
| `add_clause(i, f, j, g)` | (x_i == f) or (x_j == g) |
| `set_value(i, f)` | x_i == f を強制 |
| `add_implies(i, f, j, g)` | (x_i == f) ならば (x_j == g) |
| `add_xor(i, j)` / `add_eq(i, j)` | x_i != x_j / x_i == x_j |
| `satisfiable()` | 充足可能か。O(N+M) |

```python
ts = TwoSAT(3)
ts.add_clause(0, True, 1, True)     # x0 or x1
ts.set_value(0, False)              # x0 = False
ts.add_xor(1, 2)                    # x1 != x2
ts.satisfiable()  # -> True
ts.answer  # -> [False, True, False]

ts = TwoSAT(1)
ts.set_value(0, True)
ts.set_value(0, False)
ts.satisfiable()  # -> False
```

**注意**
- `answer`（bool のリスト）は `satisfiable()` が True を返した後にだけ有効。

## warshall_floyd.py — Warshall-Floyd 法

全点対最短路。辺を 1 本追加したときの O(N²) 更新と、経路復元も持つ。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `warshall_floyd(d)` | 距離行列を完成させる（d を書き換えて返す） | O(N³) |
| `add_edge(d, u, v, c, directed=False)` | 計算済みの d に辺を追加して更新 | O(N²) |
| `warshall_floyd_with_next(d)` | 経路復元用の `nxt` を返す | O(N³) |
| `restore_path(nxt, s, t)` | s → t の頂点列（到達不能なら `None`） | O(パス長) |

入力は N×N の隣接行列（`d[i][i] = 0`、辺が無いところは `INF`）。

```python
def make():
    d = [[INF] * 4 for _ in range(4)]
    for i in range(4):
        d[i][i] = 0
    for u, v, c in [(0, 1, 3), (1, 2, 4), (0, 2, 10)]:
        d[u][v] = min(d[u][v], c)
    return d

d = warshall_floyd(make())
d[0][2]  # -> 7
d[0][3] == INF  # -> True
add_edge(d, 2, 3, 1, directed=True)
d[0][3]  # -> 8

d = make()
nxt = warshall_floyd_with_next(d)
restore_path(nxt, 0, 2)  # -> [0, 1, 2]
restore_path(nxt, 2, 0)  # -> None
```

**注意**
- 行列を破壊的に更新する（`warshall_floyd_with_next` も d を完成させる）。
- 負閉路の有無は `any(d[i][i] < 0 for i in range(n))` で判定する。負閉路があるとき他の値は信用できない。
- 多重辺があるときは、行列に入れる時点で `min` を取っておく。
