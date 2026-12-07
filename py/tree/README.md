# 木（py/tree）

各ファイルはコピペで単独動作する（標準ライブラリのみ・非再帰）。コード例の `# -> 値` は実行結果。
頂点は 0-indexed。`rerooting` だけ辺リストを受け取り、他は隣接リスト `g[v] = [隣接頂点, ...]` を受け取る。

| ファイル | 内容 |
|---|---|
| [`auxiliary_tree.py`](#auxiliary_treepy--補助木virtual-tree) | 補助木（Virtual Tree） |
| [`centroid_decomposition.py`](#centroid_decompositionpy--重心分解) | 重心分解 |
| [`dsu_on_tree.py`](#dsu_on_treepy--dsu-on-treesack) | DSU on Tree（Sack） |
| [`euler_tour.py`](#euler_tourpy--オイラーツアー) | オイラーツアー |
| [`hld.py`](#hldpy--hl分解) | HL分解 |
| [`lca.py`](#lcapy--最小共通祖先ダブリング) | 最小共通祖先（ダブリング） |
| [`rerooting.py`](#rerootingpy--全方位木dp) | 全方位木DP |
| [`tree_diameter.py`](#tree_diameterpy--木の直径) | 木の直径 |
| [`tree_hash.py`](#tree_hashpy--木の同型ハッシュ) | 木の同型ハッシュ |

## auxiliary_tree.py — 補助木（Virtual Tree）

指定した頂点集合とそれらの LCA だけを残して木を圧縮する。「頂点集合のサイズの総和が小さい」クエリで使う。

| 操作 | 計算量 |
|---|---|
| `AuxiliaryTree(g, root=0)` | O(N) |
| `build(vs)` → (nodes, par) | O(K log K + K log N)（K = len(vs)） |
| `lca(u, v)` | O(log N) |

入力は隣接リスト。属性 `depth[v]`、`tin[v]`（行きがけ順）も使える。

```python
#        0
#       / \
#      1   2
#     / \   \
#    3   4   5
g = [[1, 2], [0, 3, 4], [0, 5], [1], [1], [2]]
aux = AuxiliaryTree(g)
nodes, par = aux.build([3, 4, 5])
nodes  # -> [0, 1, 4, 3, 5]
par  # -> [-1, 0, 1, 1, 0]
aux.depth[5] - aux.depth[0]  # -> 2
aux.build([3, 4])  # -> ([1, 4, 3], [-1, 1, 1])
```

**注意**
- `nodes` は補助木の頂点（元の頂点番号）の行きがけ順で、`nodes[0]` が根。`par[i]` は `nodes[i]` の親の**元の頂点番号**（根は -1）。
- `nodes` を逆順に見れば子 → 親の順になり、木 DP がそのまま書ける。
- 補助木の辺 `(par[i], nodes[i])` の長さは `depth[nodes[i]] - depth[par[i]]`。
- 圧縮後の頂点数は高々 2K − 1。`vs` が空なら `([], [])`、重複があってもよい。

## centroid_decomposition.py — 重心分解

重心を取り除く操作を繰り返し、重心木を作る。「パスの数え上げ」や「頂点からの距離クエリ」に使う。

| 関数 | 計算量 |
|---|---|
| `centroid_decomposition(g)` → (order, cpar, cdepth) | O(N log N) |

入力は隣接リスト（森でもよい）。

```python
g = [[1], [0, 2], [1, 3], [2, 4], [3]]         # パス 0-1-2-3-4
order, cpar, cdepth = centroid_decomposition(g)
order[0]  # -> 2
cpar[2]  # -> -1
max(cdepth)  # -> 2

# 使い方: 重心 c ごとに、c を含む「未使用頂点だけの連結成分」を走査する
used = [False] * 5
sizes = []
for c in order:
    stack = [c]
    seen = {c}
    while stack:
        v = stack.pop()
        for u in g[v]:
            if not used[u] and u not in seen:
                seen.add(u)
                stack.append(u)
    sizes.append(len(seen))
    used[c] = True
sizes[0]  # -> 5
sum(sizes) <= 5 * 3  # -> True
```

**注意**
- `order` は重心として取り除く順（重心木の親が必ず子より前）。`cpar[v]` は重心木での親（最上位は -1）、`cdepth[v]` は重心木での深さ（高々 log₂N）。
- 上の例のように `used` を立てながら `order` の順に処理すると、各重心の担当成分のサイズの合計が O(N log N) になる。
- 重心木の祖先を辿る使い方: `x = v; while x != -1: ...; x = cpar[x]`。任意の 2 頂点の重心木での LCA は、元の木のパス上にある。

## dsu_on_tree.py — DSU on Tree（Sack）

「各頂点 v について、v の部分木の頂点全体の集合に対するクエリ」をまとめて処理する。

| 関数 | 計算量 |
|---|---|
| `dsu_on_tree(g, root, add, query, remove=None, reset=None)` | add / remove の呼び出しが合計 O(N log N) 回 |

入力は隣接リスト。`add(v)` で頂点をデータ構造に入れ、`query(v)` は「v の部分木ちょうど全部」が入った状態で呼ばれる。

```python
# 各部分木に含まれる色の種類数
g = [[1, 2], [0, 3, 4], [0], [1], [1]]
color = [0, 1, 0, 1, 2]
cnt = [0] * 3
kinds = [0]
ans = [0] * 5

def add(v):
    c = color[v]
    if cnt[c] == 0:
        kinds[0] += 1
    cnt[c] += 1

def remove(v):
    c = color[v]
    cnt[c] -= 1
    if cnt[c] == 0:
        kinds[0] -= 1

def query(v):
    ans[v] = kinds[0]

dsu_on_tree(g, 0, add, query, remove)
ans  # -> [3, 2, 1, 1, 1]
```

**注意**
- `remove`（add の逆操作）か `reset`（データ構造を空にする）のどちらかは必須。
- `reset` は入っている頂点数に比例する時間以下で動くこと。毎回大きな配列を作り直すと O(N²) になる。
- 終了時、根の部分木はデータ構造に入ったままになる。

## euler_tour.py — オイラーツアー

木を列に直し、部分木クエリや根からのパスクエリを列の区間クエリにする。BIT やセグ木と組み合わせる。

| 操作 | 計算量 |
|---|---|
| `EulerTour(g, root=0)` | O(N) |
| `is_ancestor(u, v)` / `subtree_size(v)` | O(1) |
| `to_seq(a)` 頂点の値の配列を列の順に並べ替える | O(N) |

入力は隣接リスト。属性は `tin` / `tout` / `order`（長さ N の列）、`down` / `up`（長さ 2N の列）、`depth` / `parent`。

```python
g = [[1, 2], [0, 3, 4], [0], [1], [1]]
et = EulerTour(g)
et.order  # -> [0, 1, 3, 4, 2]
(et.tin[1], et.tout[1])  # -> (1, 4)
et.subtree_size(1)  # -> 3
et.is_ancestor(1, 4)  # -> True
et.is_ancestor(2, 4)  # -> False

a = [10, 20, 30, 40, 50]            # 頂点の値
seq = et.to_seq(a)
seq  # -> [10, 20, 40, 50, 30]
sum(seq[et.tin[1]:et.tout[1]])  # -> 110
```

**注意**
- v の部分木 = 列の `[tin[v], tout[v])`。`tin[v]` が v 自身の位置。
- 根からのパス和は長さ 2N の列を使う: `down[v]` に +x、`up[v]` に −x を置くと、根 → v のパス和 = `[0, down[v] + 1)` の和。
- `is_ancestor(u, v)` は u == v でも True。

## hld.py — HL分解

木を列に並べ替え、パスを O(log N) 個の区間、部分木を 1 個の区間に直す。値は持たず、セグ木などと組み合わせる。

| 操作 | 計算量 |
|---|---|
| `HLD(g, root=0)` | O(N) |
| `lca(u, v)` / `dist(u, v)` / `la(v, k)` / `jump(u, v, k)` | O(log N) |
| `path(u, v, edge=False)` → `[(l, r), ...]`（順不同） | O(log N) |
| `path_ordered(u, v, edge=False)` → `[(l, r, rev), ...]`（u → v の順） | O(log N) |
| `subtree(v, edge=False)` → `(l, r)` | O(1) |
| `is_ancestor(u, v)` | O(1) |

入力は隣接リスト。属性は `pos[v]`（列での位置）、`order[i]`、`parent`、`depth`、`size`、`head`。

```python
g = [[1, 2], [0, 3, 4], [0], [1], [1]]
a = [10, 20, 30, 40, 50]
hld = HLD(g)
hld.lca(3, 4)  # -> 1
hld.dist(3, 2)  # -> 3
hld.la(3, 2)  # -> 0
hld.jump(3, 2, 1)  # -> 1

# 頂点に値: 1点更新・パス和・部分木和（SegTree は ds/segtree.py）
seg = SegTree(lambda x, y: x + y, 0, [a[v] for v in hld.order])
sum(seg.prod(l, r) for l, r in hld.path(3, 2))  # -> 100
seg.set(hld.pos[1], 0)
sum(seg.prod(l, r) for l, r in hld.path(3, 2))  # -> 80
l, r = hld.subtree(1)
seg.prod(l, r)  # -> 90

# 辺 (parent[c], c) の値を pos[c] に置く約束で、パス上の辺の本数を数える
sum(r - l for l, r in hld.path(3, 2, edge=True))  # -> 3
```

**注意**
- `path()` は順不同で、可換な演算（和・min など）用。非可換な演算は `path_ordered()` を使い、`rev=True` の区間は逆向きに合成する（`op(a, b)` のセグ木と `op(b, a)` のセグ木の 2 本を持つ）。
- `edge=True` は辺に値がある場合。辺の値を子側の `pos[c]` に置くと、区間に LCA（部分木なら v 自身）の位置が入らなくなる。
- `la` / `jump` は範囲外なら -1。`is_ancestor(u, v)` は u == v でも True。
- PyPy の目安: N = Q = 2e5 の 1点更新＋パス和で約 0.6 秒。

## lca.py — 最小共通祖先（ダブリング）

LCA、2 頂点間の距離、k 個上の祖先、パス上の k 番目の頂点。

| 操作 | 計算量 |
|---|---|
| `LCA(g, root=0)` | O(N log N) |
| `lca(u, v)` / `dist(u, v)` / `la(v, k)` / `jump(u, v, k)` / `is_on_path(u, v, x)` | O(log N) |

入力は隣接リスト。属性は `depth[v]`（根からの辺数）、`parent[v]`（根は -1）。

```python
g = [[1, 2], [0, 3, 4], [0], [1], [1]]
t = LCA(g)
t.lca(3, 4)  # -> 1
t.lca(3, 2)  # -> 0
t.dist(3, 2)  # -> 3
t.la(3, 2)  # -> 0
t.la(3, 3)  # -> -1
t.jump(3, 2, 2)  # -> 0
t.is_on_path(3, 2, 1)  # -> True
t.is_on_path(3, 2, 4)  # -> False
```

**注意**
- `la` は根を越えるなら -1、`jump` はパス長を越えるなら -1。
- 重み付きの距離は、根からの距離 `wd[v]` を別に求めて `wd[u] + wd[v] - 2 * wd[t.lca(u, v)]`。
- 根から到達できない頂点は `depth = -1` のままで、クエリに使えない。
- メモリは O(N log N)。LCA だけでよく N が大きいときは `hld.py` の方が軽い。
- PyPy の目安: N = Q = 5e5 で約 1.6 秒。

## rerooting.py — 全方位木DP

「各頂点を根としたときの木 DP の値」を全頂点について O(N) で求める。

| 関数 | 計算量 |
|---|---|
| `rerooting(n, edges, merge, e, put_edge, put_vertex)` → `ans[v]` | O(N)（各関数の呼び出し回数） |

入力は辺リスト `edges = [(u, v), ...]`（N−1 本。辺番号 = リスト内の位置）。木 DP を次の形で書く:

`dp[v] = put_vertex(merge(put_edge(dp[c1], v, c1, i1), put_edge(dp[c2], v, c2, i2), ...), v)`

- `merge(a, b)`: 子からの寄与どうしをまとめる（単位元 `e`）
- `put_edge(x, p, c, i)`: 子 c の値 x を、辺 i（p-c）を通して親 p へ渡す値に変換
- `put_vertex(x, v)`: まとめた値に頂点 v 自身の情報を加える

```python
edges = [(0, 1), (0, 2), (1, 3), (1, 4)]
w = [1, 5, 2, 3]                                  # 辺の重み

# 各頂点から最も遠い頂点までの距離
rerooting(5, edges, max, 0, lambda x, p, c, i: x + w[i], lambda x, v: x)  # -> [5, 6, 9, 8, 9]

# 各頂点を根としたときの、全頂点までの距離（辺数）の総和   値 = (距離和, 頂点数)
merge = lambda a, b: (a[0] + b[0], a[1] + b[1])
put_edge = lambda x, p, c, i: (x[0] + x[1], x[1])
put_vertex = lambda x, v: (x[0], x[1] + 1)
[x[0] for x in rerooting(5, edges, merge, (0, 0), put_edge, put_vertex)]  # -> [6, 5, 9, 8, 8]
```

**注意**
- `merge` は可換・結合的であること。
- 他の木ライブラリと違い、隣接リストではなく `(n, edges)` を渡す。

## tree_diameter.py — 木の直径

直径の長さとパスを求める。各頂点の離心数（最も遠い頂点までの距離）も求められる。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `tree_diameter(g, weighted=False, start=0)` | (直径の長さ, パスの頂点列) | O(N) |
| `tree_eccentricity(g, weighted=False)` | 各頂点から最も遠い頂点までの距離 | O(N) |

入力は隣接リスト。`weighted=False` なら `g[v] = [to, ...]`、`weighted=True` なら `g[v] = [(to, w), ...]`（w は非負）。

```python
g = [[1, 2], [0, 3, 4], [0], [1], [1]]
d, path = tree_diameter(g)
d  # -> 3
(path[0], path[-1]) in [(2, 3), (3, 2), (2, 4), (4, 2)]  # -> True
tree_eccentricity(g)  # -> [2, 2, 3, 3, 3]

gw = [[(1, 1), (2, 5)], [(0, 1), (3, 2), (4, 3)], [(0, 5)], [(1, 2)], [(1, 3)]]
d, path = tree_diameter(gw, weighted=True)
d  # -> 9
sorted([path[0], path[-1]])  # -> [2, 4]
```

**注意**
- 森のときは `start` を含む連結成分の直径を返す。頂点数 1 なら `(0, [start])`。
- `tree_eccentricity` は連結な木であること。
- 重みなしの木の中心は `path[len(path) // 2]`。

## tree_hash.py — 木の同型ハッシュ

根付き木・根なし木の同型判定（子の順番を無視して同じ形か）をハッシュで行う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `rooted_tree_hash(g, root=0)` | `h[v]` = v を根とする部分木のハッシュ | O(N) |
| `tree_hash(g)` | 根なし木のハッシュ | O(N) |
| `tree_centroids(g)` | 木の重心（1 個または 2 個） | O(N) |

入力は隣接リスト（無向）。

```python
g1 = [[1, 2], [0, 3], [0], [1]]          # 0 の子が 1, 2。1 の子が 3
g2 = [[1, 2], [0], [0, 3], [2]]          # 0 の子が 1, 2。2 の子が 3（子の順番だけ違う）
rooted_tree_hash(g1)[0] == rooted_tree_hash(g2)[0]  # -> True
rooted_tree_hash(g1, 0)[0] == rooted_tree_hash(g1, 3)[3]  # -> False
tree_hash(g1) == tree_hash(g2)  # -> True

len(set(rooted_tree_hash(g1)))  # -> 3
sorted(tree_centroids(g1))  # -> [0, 1]
```

**注意**
- 乱数を使うので、ハッシュ値そのものは実行ごとに変わる。同じ実行の中では、別の木どうしでも比較できる。
- 一致判定は確率的（mod 2^61 − 1）。同型でない木が一致する確率はごく小さい。
- `tree_hash` は連結で N ≥ 1 であること。重心を根としたハッシュのうち小さい方を返す。
- 木全体の根付きハッシュは `h[root]`。`len(set(h))` で「同型な部分木の種類数」が求まる。
