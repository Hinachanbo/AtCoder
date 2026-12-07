# データ構造（py/ds）

| ファイル | 内容 |
|---|---|
| [`binary_trie.py`](#binary_triepy--binary-trie) | Binary Trie |
| [`cartesian_tree.py`](#cartesian_treepy--cartesian-tree) | Cartesian Tree |
| [`cht.py`](#chtpy--convex-hull-trick--li-chao-tree) | Convex Hull Trick / Li Chao Tree |
| [`cumulative_sum_2d.py`](#cumulative_sum_2dpy--2次元累積和2次元-imos) | 2次元累積和・2次元 imos |
| [`deque_swag.py`](#deque_swagpy--両端-swag) | 両端 SWAG |
| [`dual_segtree.py`](#dual_segtreepy--双対セグメント木) | 双対セグメント木 |
| [`dynamic_segtree.py`](#dynamic_segtreepy--動的セグメント木) | 動的セグメント木 |
| [`fenwick_tree.py`](#fenwick_treepy--fenwick-tree-bit) | Fenwick Tree (BIT) |
| [`fenwick_tree_2d.py`](#fenwick_tree_2dpy--2次元-fenwick-tree) | 2次元 Fenwick Tree |
| [`interval_set.py`](#interval_setpy--区間を-set-で管理) | 区間を set で管理 |
| [`lazy_segtree.py`](#lazy_segtreepy--遅延評価セグメント木) | 遅延評価セグメント木 |
| [`linked_list.py`](#linked_listpy--双方向連結リスト) | 双方向連結リスト |
| [`meldable_heap.py`](#meldable_heappy--マージ可能ヒープ) | マージ可能ヒープ |
| [`mo.py`](#mopy--mos-algorithm) | Mo's algorithm |
| [`offline_rectangle.py`](#offline_rectanglepy--オフライン矩形クエリ) | オフライン矩形クエリ |
| [`partially_persistent_union_find.py`](#partially_persistent_union_findpy--部分永続-union-find) | 部分永続 Union-Find |
| [`persistent_segtree.py`](#persistent_segtreepy--永続セグメント木) | 永続セグメント木 |
| [`range_tree.py`](#range_treepy--領域木bit-on-bit) | 領域木（BIT on BIT） |
| [`removable_heap.py`](#removable_heappy--削除可能ヒープ両端優先度付きキュー) | 削除可能ヒープ・両端優先度付きキュー |
| [`rollback_union_find.py`](#rollback_union_findpy--undo-付き-union-findオフライン動的連結性) | undo 付き Union-Find・オフライン動的連結性 |
| [`segtree.py`](#segtreepy--セグメント木) | セグメント木 |
| [`segtree_beats.py`](#segtree_beatspy--segment-tree-beats) | Segment Tree Beats |
| [`slope_trick.py`](#slope_trickpy--slope-trick) | Slope Trick |
| [`sorted_multiset.py`](#sorted_multisetpy--順序付き多重集合順序付き集合) | 順序付き多重集合・順序付き集合 |
| [`sparse_table.py`](#sparse_tablepy--sparse-table--disjoint-sparse-table) | Sparse Table / Disjoint Sparse Table |
| [`sqrt_decomposition.py`](#sqrt_decompositionpy--平方分割雛形) | 平方分割（雛形） |
| [`swag.py`](#swagpy--sliding-window-aggregationスライド最小値) | Sliding Window Aggregation・スライド最小値 |
| [`treap.py`](#treappy--暗黙キー-treap) | 暗黙キー Treap |
| [`union_find.py`](#union_findpy--union-find) | Union-Find |
| [`wavelet_matrix.py`](#wavelet_matrixpy--wavelet-matrix) | Wavelet Matrix |
| [`weighted_union_find.py`](#weighted_union_findpy--重みポテンシャル付き-union-find) | 重み（ポテンシャル）付き Union-Find |

## binary_trie.py — Binary Trie
非負整数の多重集合。「xor をかけた状態」での最小・最大・k番目・個数が取れる。xor 最小/最大の相方探しや、全体 xor つきの集合管理に使う。

| 操作 | 計算量 |
|---|---|
| `add(x, c=1)` / `discard(x, c=1)` / `count(x)` | O(bit_len) |
| `kth(k, xor=0)` / `min_xor(x)` / `max_xor(x)` | O(bit_len) |
| `count_less(x, xor=0)` | O(bit_len) |

```python
bt = BinaryTrie(bit_len=30)       # 0 以上 2**30 未満を管理
for x in [5, 1, 9, 5]:
    bt.add(x)
len(bt), bt.count(5)              # -> (4, 2)
bt.kth(0), bt.kth(2)              # -> (1, 5)    0-indexed で k 番目に小さい値
bt.min_xor(4), bt.max_xor(4)      # -> (1, 13)   min(v ^ 4), max(v ^ 4)
bt.count_less(6)                  # -> 3         v < 6 の個数
bt.kth(0, xor=8)                  # -> 1         {v ^ 8} の最小値（9 ^ 8）
bt.discard(5), bt.discard(7)      # -> (True, False)
```

**注意**
- `kth` / `min_xor` / `max_xor` が返すのは **xor をかけた後の値**（元の要素ではない）。
- 「全要素に xor」は、外で累積 xor を持って各クエリの `xor` 引数に渡す。
- 削除してもノードは残る（メモリは追加回数 × bit_len）。

## cartesian_tree.py — Cartesian Tree
区間の最小値の位置を根にした二分木を O(N) で作る。ヒストグラムの最大長方形、「各要素が最小値になる区間」の数え上げに使う。

| 関数 | 戻り値 | 計算量 |
|---|---|---|
| `cartesian_tree(a)` | `(root, par, left, right)` | O(N) |
| `subtree_ranges(a)` | `(lo, hi)`：a[i] が最小となる極大区間 `[lo[i], hi[i])` | O(N) |

```python
a = [3, 1, 4, 1, 5]
root, par, left, right = cartesian_tree(a)
root                              # -> 1
par                               # -> [1, -1, 3, 1, 3]
lo, hi = subtree_ranges(a)
lo, hi                            # -> ([0, 0, 2, 2, 4], [1, 5, 3, 5, 5])

# ヒストグラムの最大長方形
h = [2, 1, 4, 5, 1, 3, 3]
lo, hi = subtree_ranges(h)
max(h[i] * (hi[i] - lo[i]) for i in range(len(h)))   # -> 8
```

**注意**
- 最小値が複数あるときは最も左が祖先になる（左は真に大きい間、右は以上の間だけ伸びる）。重複なく数え上げられる。
- 最大値を根にするなら `cartesian_tree([-v for v in a])`。
- 空配列では `root == -1`。

## cht.py — Convex Hull Trick / Li Chao Tree
直線 `y = a*x + b` の集合に対し、x での最小値（最大値）を求める。`dp[i] = min_j (a_j * x_i + b_j)` 型の DP 高速化に使う。

| クラス | 操作 | 計算量 |
|---|---|---|
| `ConvexHullTrick` | `add(a, b)` | ならし O(1) |
| | `query(x)` | O(log N) |
| `LiChaoTree` | `add_line(a, b)` / `query(x)` | O(log N) |
| | `add_segment(a, b, l, r)` | O(log² N) |

```python
cht = ConvexHullTrick()                  # 最小値。最大値は ConvexHullTrick(is_min=False)
cht.add(2, 0); cht.add(0, 3); cht.add(-1, 10)    # 傾きは単調に追加する
cht.query(0), cht.query(2), cht.query(10)        # -> (0, 3, 0)

lct = LiChaoTree([0, 2, 5, 10])          # クエリする x 座標を先に全部渡す
lct.add_line(1, 0); lct.add_line(-1, 6)  # 傾きの順は任意
lct.query(0), lct.query(2), lct.query(5)         # -> (0, 2, 1)
lct.add_segment(0, -100, 2, 6)           # 2 <= x < 6 でだけ有効な y = -100
lct.query(2), lct.query(10)                      # -> (-100, -4)
```

**注意**
- `ConvexHullTrick` は傾きが広義単調（増加・減少どちらでも可、自動判定）でないと `ValueError`。クエリの x は任意順でよい。直線が無い状態の `query` はエラー。
- `LiChaoTree.query(x)` の x は構築時に渡した `xs` に含まれている必要がある。有効な直線が無ければ `INF`（最大値版は `-INF`）。
- どちらも整数演算で誤差なし。クエリが x の単調順でも二分探索する（ポインタ式は無い）。

## cumulative_sum_2d.py — 2次元累積和・2次元 imos
グリッドの長方形和を O(1) で求める／長方形への一様加算をまとめて反映する。すべて 0-indexed・半開区間。

| クラス | 操作 | 計算量 |
|---|---|---|
| `CumulativeSum2D(grid)` | 構築 | O(HW) |
| | `sum(i1, j1, i2, j2)` | O(1) |
| `Imos2D(h, w)` | `add(i1, j1, i2, j2, x=1)` | O(1) |
| | `build()` | O(HW) |

```python
cs = CumulativeSum2D([[1, 2, 3],
                      [4, 5, 6]])
cs.sum(0, 0, 2, 3)                # -> 21   全体
cs.sum(0, 1, 2, 3)                # -> 16   行 0..1、列 1..2
cs.sum(1, 0, 2, 1)                # -> 4

im = Imos2D(3, 4)
im.add(0, 0, 2, 2, 1)             # 行 0..1、列 0..1 に +1
im.add(1, 1, 3, 4, 10)
im.build()                        # -> [[1, 1, 0, 0], [1, 11, 10, 10], [0, 10, 10, 10]]
```

**注意**
- 引数の順は `(行の始, 列の始, 行の終, 列の終)`。
- 更新のある長方形和は `fenwick_tree_2d.py`、座標が大きく疎なら `offline_rectangle.py`。

## deque_swag.py — 両端 SWAG
両端に追加・両端から削除でき、全体の積（min・gcd・行列積など逆元の無い演算）が取れる両端キュー。尺取りで左右どちらも動く場合に使う。

| 操作 | 計算量 |
|---|---|
| `append(x)` / `appendleft(x)` | O(1) |
| `pop()` / `popleft()` | ならし O(1) |
| `prod()` / `dq[i]` / `len(dq)` | O(1) |

```python
dq = DequeSWAG(min, 10**18)       # (op, 単位元)
dq.append(3); dq.append(1); dq.appendleft(5)     # 中身: 5, 3, 1
dq.prod(), len(dq), dq[0]         # -> (1, 3, 5)
dq.pop(), dq.prod()               # -> (1, 3)    右端を削除して返す
dq.popleft(), dq.prod()           # -> (5, 3)
```

**注意**
- `op` は結合則だけ満たせばよい（非可換でも左から順に畳み込む）。空のときの `prod()` は単位元。
- 片端だけから出し入れするなら `swag.py` のほうが軽い（そちらの `pop()` は値を返さない）。

## dual_segtree.py — 双対セグメント木
区間に作用をかけ、1点の値を取得する。遅延セグ木より軽い。区間加算・区間 chmin・区間代入のあとに各点を見る問題に使う。

| 操作 | 計算量 |
|---|---|
| `apply(l, r, f)` | O(log N) |
| `get(p)` / `set(p, f)` | O(log N) |

```python
# 区間加算・1点取得（可換なので commutative=True で速くなる）
seg = DualSegTree(lambda f, g: f + g, 0, 5, commutative=True)
seg.apply(0, 3, 10); seg.apply(2, 5, 1)
[seg.get(i) for i in range(5)]    # -> [10, 10, 11, 1, 1]

# 区間代入・1点取得（非可換。恒等作用は None）
seg = DualSegTree(lambda f, g: g if f is None else f, None, 5)
seg.apply(0, 4, 7); seg.apply(2, 5, 9)
[seg.get(i) for i in range(5)]    # -> [7, 7, 9, 9, 9]
```

**注意**
- コンストラクタは `(composition, id_, n)`。初期配列は渡せない。`get(p)` が返すのは**作用の合成**なので、初期値への適用は自分で行う（加算・chmin・代入は作用をそのまま値として使える）。
- `composition(f, g)` は「g の後に f」。`commutative=True` は作用が可換なときだけ指定する。

## dynamic_segtree.py — 動的セグメント木
必要なノードだけ作るセグ木。添字が 10^18 まであり、クエリを先読みできない（座標圧縮できない）ときに使う。

| 操作 | 計算量 |
|---|---|
| `set(p, x)` / `get(p)` | O(log N) |
| `prod(l, r)` / `all_prod()` | O(log N) / O(1) |
| `max_right(l, f)` / `min_left(r, f)` | O(log N) |

```python
seg = DynamicSegTree(lambda a, b: a + b, 0, 10**18)   # (op, 単位元, 添字の上限)
seg.set(5, 3); seg.set(10**17, 4); seg.set(10**18 - 1, 5)
seg.prod(0, 10**17)               # -> 3
seg.prod(6, 10**18)               # -> 9
seg.all_prod(), seg.get(7)        # -> (12, 0)
seg.max_right(0, lambda s: s <= 6)        # -> 100000000000000000
seg.min_left(10**18, lambda s: s <= 6)    # -> 100000000000000001
```

**注意**
- メモリは `set` 1回あたり O(log N) ノード。クエリを先読みできるなら「座標圧縮＋`segtree.py`」のほうが速い。
- `max_right` / `min_left` の `f` は単調で `f(e) == True` であること。
- C++ 版にある `reset(l, r)` は無い。

## fenwick_tree.py — Fenwick Tree (BIT)
点加算・区間和。同じファイルに区間加算版と転倒数も入っている。0-indexed・半開区間。

| クラス・関数 | 操作 | 計算量 |
|---|---|---|
| `FenwickTree(n, data=None)` | 構築 | O(N) |
| | `add(i, x)` / `sum(r)` / `range_sum(l, r)` / `get(i)` | O(log N) |
| | `lower_bound(w)` | O(log N) |
| `RangeAddFenwickTree(n)` | `add(l, r, x)` / `sum(r)` / `range_sum(l, r)` | O(log N) |
| `inversion_number(a)` | 転倒数 | O(N log N) |

```python
bit = FenwickTree(5, [1, 2, 3, 4, 5])
bit.add(0, 10)                    # a = [11, 2, 3, 4, 5]
bit.sum(3), bit.range_sum(1, 4), bit.get(0)      # -> (16, 9, 11)
bit.lower_bound(13)               # -> 2   sum(i) >= 13 となる最小の i

# k 番目に小さい値（値を添字にして個数を持つ）: lower_bound(k) - 1
cnt = FenwickTree(10)
for v in [7, 2, 2, 9]:
    cnt.add(v, 1)
cnt.lower_bound(3) - 1            # -> 7   3 番目(1-indexed)に小さい値

ra = RangeAddFenwickTree(5)
ra.add(1, 4, 10); ra.add(0, 2, 1)                # a = [1, 11, 10, 10, 0]
ra.sum(2), ra.range_sum(1, 5)     # -> (12, 31)

inversion_number([3, 1, 2])       # -> 2
```

**注意**
- `lower_bound` は全要素が非負のときだけ使える。総和が `w` に届かなければ `n + 1` を返す。
- `sum(r)` は `a[0..r)` の和（r は含まない）。
- `inversion_number` は内部で座標圧縮するので値は何でもよい。等しい値どうしは数えない。
- PyPy 3.11 で N=2e5・add と sum を各 5e5 回が約 0.1 秒。

## fenwick_tree_2d.py — 2次元 Fenwick Tree
点加算・長方形和。H×W が配列で持てる大きさのグリッド用。0-indexed・半開区間。

| 操作 | 計算量 |
|---|---|
| `add(i, j, x)` | O(log H log W) |
| `sum(i, j)` / `range_sum(i1, j1, i2, j2)` / `get(i, j)` | O(log H log W) |

```python
bit = FenwickTree2D(3, 4)         # 3 行 4 列
bit.add(0, 0, 1); bit.add(1, 2, 5); bit.add(2, 3, 7)
bit.sum(2, 3)                     # -> 6    行 0..1、列 0..2 の和
bit.range_sum(1, 1, 3, 4)         # -> 12   行 1..2、列 1..3 の和
bit.get(1, 2)                     # -> 5
```

**注意**
- メモリ O(HW)。座標が大きく点が疎なら `offline_rectangle.py`（オフライン）か `range_tree.py`（オンライン）を使う。

## interval_set.py — 区間を set で管理
整数の集合を、交わらない半開区間 `[l, r)` の列として持つ。重なる区間・隣接する区間は自動でまとめる。「塗られた範囲の管理」「mex」に使う。

| 操作 | 内容 |
|---|---|
| `add(l, r)` / `remove(l, r)` | 追加・削除。増えた／減った要素数を返す |
| `add_point(x)` / `remove_point(x)` | 1点の追加・削除 |
| `x in s` / `get(x)` / `same(x, y)` | 含むか／含む区間／同じ区間か |
| `mex(x=0)` | x 以上で含まれない最小の整数 |
| `s.total` / `len(s)` / `for l, r in s` | 要素数／区間数／昇順に列挙 |

```python
s = IntervalSet()
s.add(1, 3), s.add(5, 8), s.add(3, 5)    # -> (2, 3, 2)   増えた要素数
list(s), len(s), s.total                 # -> ([(1, 8)], 1, 7)
4 in s, 8 in s, s.get(4)                 # -> (True, False, (1, 8))
s.mex(0), s.mex(1)                       # -> (0, 8)
s.remove(2, 6)                           # -> 4
list(s)                                  # -> [(1, 2), (6, 8)]
s.same(6, 7), s.same(1, 6)               # -> (True, False)
```

**注意**
- `[1, 3)` と `[3, 5)` のように隣接する区間も1つにまとまる（まとめたくない用途には使えない）。
- 計算量は二分探索 O(log N) ＋ リストの挿入・削除 O(区間数)。区間数 2×10^5 程度までは実用的だが、それ以上で更新が多いと遅くなる。

## lazy_segtree.py — 遅延評価セグメント木
区間作用・区間積。汎用の `LazySegTree` と、頻出パターンを関数なしで使える特化版 `RangeAddRangeMin` / `RangeAffineRangeSum` が入っている。

| クラス | 操作 | 計算量 |
|---|---|---|
| `LazySegTree(op, e, mapping, composition, id_, n または 配列)` | `apply(l, r, f)` / `prod(l, r)` / `set` / `get` / `apply_point` | O(log N) |
| | `max_right(l, g)` / `min_left(r, g)` | O(log N) |
| `RangeAddRangeMin(n または 配列, is_max=False)` | `apply(l, r, x)` / `prod(l, r)` / `get` / `set` | O(log N) |
| `RangeAffineRangeSum(n または 配列, mod=998244353)` | `apply(l, r, b, c)` / `prod(l, r)` / `get` / `set` | O(log N) |

```python
INF = 10**18
# 区間加算・区間最小（汎用版）
seg = LazySegTree(min, INF, lambda f, x: f + x, lambda f, g: f + g, 0, [5, 3, 8, 6])
seg.apply(1, 3, 10)               # a = [5, 13, 18, 6]
seg.prod(0, 4), seg.prod(1, 3), seg.get(2)       # -> (5, 13, 18)
seg.min_left(4, lambda v: v >= 6)                # -> 1   min(a[l..4)) >= 6 となる最小の l

# 区間加算・区間和（汎用版）: 値を 和 << 32 | 長さ に詰める
MASK = (1 << 32) - 1
seg = LazySegTree(lambda a, b: a + b, 0,
                  lambda f, x: x + ((f * (x & MASK)) << 32),
                  lambda f, g: f + g, 0, [(v << 32) | 1 for v in [1, 2, 3, 4]])
seg.apply(0, 3, 10)
seg.prod(0, 4) >> 32              # -> 40

# 特化版: 区間加算・区間最小
seg = RangeAddRangeMin([5, 3, 8, 6])
seg.apply(1, 3, 10)
seg.prod(0, 4), seg.prod(1, 3)    # -> (5, 13)

# 特化版: 区間アフィン a[i] = b*a[i] + c・区間和 (mod)
seg = RangeAffineRangeSum([1, 2, 3, 4])
seg.apply(0, 3, 2, 1)             # a = [3, 5, 7, 4]
seg.prod(0, 4)                    # -> 19
seg.apply(1, 4, 0, 5)             # 区間代入は b=0。a = [3, 5, 5, 5]
seg.prod(0, 4)                    # -> 18
```

**注意**
- `composition(f, g)` は「g の後に f」。`mapping(f, x)` は値 x に作用 f を適用する。
- 作用が区間長に依存する場合（区間和に区間加算など）は、値に長さを持たせる。タプル `(和, 長さ)` は遅いので、上の例のように1整数に詰める。
- 区間代入のように恒等作用が数値で表せないときは `id_=None` にし、`mapping = lambda f, x: x if f is None else f`、`composition = lambda f, g: g if f is None else f` とする。
- 特化版には `max_right` / `min_left` が無い。`RangeAffineRangeSum` の `b`, `c` は 0 以上 mod 未満で渡す（減算は `mod - x`）。
- PyPy 3.11、N=Q=2e5 の目安：区間加算・区間最小は汎用 約 0.75 秒／特化 約 0.65 秒。区間アフィン・区間和は1整数詰め・特化とも約 1.1 秒、タプルだと約 2.7 秒。特化版の利点は速度ではなく書きやすさ。

## linked_list.py — 双方向連結リスト
辞書で作る双方向連結リスト。キー（値）を指定して、その前後への挿入・削除・前後の参照が O(1)。

| 操作 | 計算量 |
|---|---|
| `insert_after(key, new)` / `insert_before(key, new)` | O(1) |
| `append(key)` / `appendleft(key)` / `remove(key)` | O(1) |
| `next(key)` / `prev(key)` / `key in ll` / `len(ll)` | O(1) |

```python
ll = LinkedList([1, 2, 3])
ll.insert_after(1, 10)            # 1, 10, 2, 3
ll.insert_before(3, 20)           # 1, 10, 2, 20, 3
ll.appendleft(0)
ll.remove(2)
list(ll), len(ll), 2 in ll        # -> ([0, 1, 10, 20, 3], 5, False)
ll.next(10), ll.prev(0), ll.next(3)      # -> (20, None, None)
```

**注意**
- 要素そのものがキーなので、**同じ値を2つ入れられない**（`ValueError`）。重複があるなら `(値, 番号)` などで一意にする。
- 存在しないキーを指定すると `KeyError`。

## meldable_heap.py — マージ可能ヒープ
2つのヒープをならし O(log N) で併合できる最小ヒープ（Skew Heap）。全要素への一様加算つき。木の部分木ごとのヒープを親へ併合していく問題に使う。

| 操作 | 計算量 |
|---|---|
| `push(r, x)` / `pop(r)` / `meld(r1, r2)` | ならし O(log N) |
| `top(r)` / `add(r, v)` / `empty(r)` | O(1) |

```python
h = MeldableHeap()                # 1つのインスタンスに複数のヒープを持つ
r1 = -1                           # 空のヒープは -1
for x in [5, 2, 8]:
    r1 = h.push(r1, x)            # 戻り値（新しい根）を必ず受け取る
r2 = h.push(-1, 1)
r2 = h.push(r2, 7)
h.add(r2, 10)                     # r2 の全要素に +10 → {11, 17}
r = h.meld(r1, r2)                # r1, r2 は以後使えない
out = []
while not h.empty(r):
    out.append(h.top(r))
    r = h.pop(r)
out                               # -> [2, 5, 8, 11, 17]
```

**注意**
- ヒープは「根のノード番号」で表す。`push` / `pop` / `meld` は新しい根を返すので、受け取り忘れると壊れる。
- 最小ヒープのみ。最大が欲しければ符号を反転して入れる。
- 空のヒープ（`r == -1`）に `top` / `pop` を呼ぶと `IndexError` になる。先に `empty(r)` で確認する。

## mo.py — Mo's algorithm
区間クエリを先読みして並べ替え、区間の端を1つずつ伸縮させて全クエリに答える。「区間内の種類数」など、追加・削除が O(1) でできるがセグ木に載らない問題に使う。

| 操作 | 計算量 |
|---|---|
| `add(l, r)` | O(1) |
| `run(add, erase, out)` | O(N√Q) 回の伸縮 |
| `order()` | O(Q log Q) |

```python
a = [1, 2, 1, 3, 2]
mo = Mo(len(a))
for l, r in [(0, 5), (1, 3), (2, 4), (3, 3)]:
    mo.add(l, r)                  # 半開区間 [l, r)。追加順に番号 0, 1, 2, ... が付く
cnt = {}; kinds = [0]; ans = [0] * 4
def add(i):                       # a[i] を区間に入れる
    cnt[a[i]] = cnt.get(a[i], 0) + 1
    if cnt[a[i]] == 1: kinds[0] += 1
def erase(i):                     # a[i] を区間から出す
    cnt[a[i]] -= 1
    if cnt[a[i]] == 0: kinds[0] -= 1
def out(q):                       # クエリ q の答えを記録
    ans[q] = kinds[0]
mo.run(add, erase, out)
ans                               # -> [3, 2, 2, 0]
```

**注意**
- 左右で処理が違うときは `mo.run(add_left, add_right, erase_left, erase_right, out)` の5引数で呼ぶ。
- PyPy は関数呼び出しが遅い。TLE するなら `mo.order()` で処理順だけ受け取り、`mo.ls[q]` / `mo.rs[q]` を見ながら while ループの中に追加・削除を直接書く（docstring に雛形あり）。
- PyPy 3.11 で N=Q=2e5 の種類数（コールバック版）が約 0.9 秒。

## offline_rectangle.py — オフライン矩形クエリ
走査＋BIT で、2次元の矩形和・区間の種類数をまとめて答える。座標は任意の整数（内部で座標圧縮）。矩形はすべて半開区間 `[xl, xr) × [yl, yr)`。

| 関数・クラス | 内容 | 計算量 |
|---|---|---|
| `static_rectangle_sum(points, queries)` | 静的な点集合の矩形和 | O((N+Q) log N) |
| `PointAddRectangleSum` | 点加算＋矩形和（時系列順） | O(K log² K) |
| `range_count_distinct(a, queries)` | 区間の種類数 | O((N+Q) log N) |

```python
pts = [(0, 0, 1), (2, 3, 10), (-5, 7, 100), (2, 3, 1000)]      # (x, y, 重み)
static_rectangle_sum(pts, [(0, 0, 3, 4), (-10, 0, 0, 10), (0, 0, 2, 3)])
# -> [1011, 100, 1]      クエリは (xl, yl, xr, yr)

pr = PointAddRectangleSum()
pr.add(1, 1, 5)
q0 = pr.query(0, 0, 2, 2)         # その時点での矩形和（質問番号 0 を返す）
pr.add(1, 1, 3)
q1 = pr.query(0, 0, 2, 2)
pr.solve()                        # -> [5, 8]   質問番号順の答え

range_count_distinct([1, 2, 1, 3, 2], [(0, 5), (1, 3), (2, 4), (3, 3)])
# -> [3, 2, 2, 0]
```

**注意**
- クエリの引数順は `(xl, yl, xr, yr)`（x の範囲・y の範囲の順ではない）。
- `PointAddRectangleSum` は `add` / `query` を時系列順に呼び、最後に `solve()` を1回呼ぶ。
- 点の個数を数えるなら重みを 1 にする。`range_count_distinct` の要素はハッシュ可能なら何でもよい。
- PyPy 3.11 の目安：`static_rectangle_sum` 点・クエリ各 2e5 で約 0.8 秒、`PointAddRectangleSum` 加算 1e5＋質問 1e5 で約 1.7 秒、`range_count_distinct` N=Q=5e5 で約 0.6 秒。
- オンラインで答える必要があるなら `range_tree.py`（ただし重い）。

## partially_persistent_union_find.py — 部分永続 Union-Find
「t 回目の merge が終わった時点」の連結性を後から質問できる。「2頂点が初めて連結になるのはいつか」を答える問題に使う。

| 操作 | 計算量 |
|---|---|
| `merge(a, b)` | O(log N) |
| `leader(a, t)` / `same(a, b, t)` / `size(a, t)` | O(log N) |
| `first_same(a, b)` | O(log² N) |

```python
uf = PartiallyPersistentUnionFind(4)     # 時刻 0 = 初期状態
uf.merge(0, 1)                    # -> True    時刻 1
uf.merge(2, 3)                    # -> True    時刻 2
uf.merge(0, 1)                    # -> False   何も繋がらなくても時刻は 3 に進む
uf.merge(1, 2)                    # -> True    時刻 4
uf.now                            # -> 4
uf.same(0, 1, 0), uf.same(0, 1, 1)       # -> (False, True)
uf.same(0, 3, 3), uf.same(0, 3)          # -> (False, True)   t 省略時は現在
uf.size(0, 0), uf.size(0, 2), uf.size(0) # -> (1, 2, 4)
uf.first_same(0, 3)               # -> 4   初めて連結になる時刻
```

**注意**
- 時刻は「`merge` を呼んだ回数」。繋がらなかった `merge` でも 1 進む（C++ 版は時刻を引数で渡すので、そこが違う）。
- `first_same(a, b)` は最後まで非連結なら `None`、`a == b` なら 0。
- 更新できるのは最新版だけ（過去の時点への `merge` はできない）。

## persistent_segtree.py — 永続セグメント木

更新のたびに新しいバージョンを作り、過去のどのバージョンに対しても区間積を取れるセグ木。「i 番目まで挿入した時点の木」を並べておき、2 つのバージョンの差で区間の情報を得る問題（区間 k 番目など）で使う。

| 操作 | 計算量 |
|---|---|
| `PersistentSegTree(op, e, n または 配列)` | O(N) |
| `set(root, p, x)`（新しい根を返す） | O(log N)、ノードも O(log N) 個増える |
| `get(root, p)` / `prod(root, l, r)` | O(log N) |
| `all_prod(root)` | O(1) |

```python
seg = PersistentSegTree(lambda a, b: a + b, 0, [1, 2, 3, 4])
r0 = seg.root                 # 初期バージョン
r1 = seg.set(r0, 1, 10)       # r0 の a[1] を 10 にした新バージョン（r0 は残る）
r2 = seg.set(r1, 3, 0)
seg.prod(r0, 0, 4)            # -> 10
seg.prod(r1, 0, 4)            # -> 18
seg.prod(r2, 0, 4)            # -> 14
seg.get(r0, 1)                # -> 2
seg.all_prod(r2)              # -> 14
```

**注意**
- バージョンは「根のノード番号」（整数）で表す。`set` の戻り値を必ず受け取ること。
- メモリは更新 1 回あたり O(log N) ノード増える。

## range_tree.py — 領域木（BIT on BIT）

加算する可能性のある点を先に登録しておくと、点加算と矩形和をオンラインで処理できる。座標は任意の整数。

| 操作 | 計算量 |
|---|---|
| `add_point(x, y)` → `build()` | 全体で O(N log N) |
| `add(x, y, w)` | O(log² N) |
| `sum(xl, yl, xr, yr)` / `prefix_sum(x, y)` | O(log² N) |

```python
rt = RangeTree()
for x, y in [(1, 2), (3, 4), (-5, 10**9)]:
    rt.add_point(x, y)        # 後で加算する点を先に全部登録する
rt.build()
rt.add(1, 2, 5)
rt.add(3, 4, 7)
rt.add(-5, 10**9, 1)
rt.sum(0, 0, 4, 5)            # -> 12   [0,4) × [0,5)
rt.sum(0, 0, 3, 5)            # -> 5
rt.prefix_sum(2, 3)           # -> 5    X < 2 かつ Y < 3
rt.sum(-10, 0, 10, 10**9 + 1) # -> 13
```

**注意**
- 矩形は半開区間 `[xl, xr) × [yl, yr)`。
- `add` できるのは `add_point` で登録済みの点だけ。
- 重い。PyPy 3.11 で加算・矩形和が各 2×10^5 回だと 9 秒程度。合計 10^5 回程度までが実用範囲。
- クエリを先読みできるなら `offline_rectangle.py` の方が軽い。

## removable_heap.py — 削除可能ヒープ・両端優先度付きキュー

`RemovableHeap` は任意の値を削除できる最小ヒープ（遅延削除）。`DoubleEndedHeap` は最小値・最大値の両方を取り出せる。

| 操作 | 計算量 |
|---|---|
| `push(x)` / `remove(x)` | ならし O(log N) |
| `top()` / `pop()`（RemovableHeap） | ならし O(log N) |
| `min()` / `max()` / `pop_min()` / `pop_max()`（DoubleEndedHeap） | ならし O(log N) |
| `count(x)` / `x in h`（DoubleEndedHeap） | O(1) |

```python
h = RemovableHeap([5, 1, 3])
h.push(2)
h.remove(1)                   # 1 を 1 個削除
h.top()                       # -> 2
h.pop()                       # -> 2
len(h)                        # -> 2

d = DoubleEndedHeap([5, 1, 3, 3])
d.min()                       # -> 1
d.max()                       # -> 5
d.remove(3)                   # -> True
d.remove(4)                   # -> False   （入っていない）
d.pop_max()                   # -> 5
d.count(3)                    # -> 1
d.max()                       # -> 3
len(d)                        # -> 2
```

**注意**
- `RemovableHeap.remove(x)` は存在確認をしない。入っていない値を消すと壊れる。確認が要るなら `DoubleEndedHeap` を使う。
- `RemovableHeap` で最大値が欲しいときは `-x` を入れる。
- `DoubleEndedHeap` は数値のみ対応（最大側を符号反転で持つため）。
- 空のときの `top()` / `min()` / `max()` は `None`。

## rollback_union_find.py — undo 付き Union-Find・オフライン動的連結性

`RollbackUnionFind` は直前の併合を取り消せる Union-Find。`OfflineDynamicConnectivity` は辺の追加・削除がある無向グラフへの質問を、まとめて処理する。

| 操作 | 計算量 |
|---|---|
| `merge` / `leader` / `same` / `size` | O(log N) |
| `undo()` | O(1) |
| `snapshot()` / `rollback(s)` | O(1) / 戻す回数ぶん |
| `OfflineDynamicConnectivity.run(f)` | 全体 O((N + Q) log Q log N) |

```python
uf = RollbackUnionFind(4)
uf.merge(0, 1)                # -> True
s = uf.snapshot()             # 今の状態を覚える
uf.merge(1, 2)
uf.merge(2, 3)
uf.same(0, 3)                 # -> True
uf.undo()                     # 直前の merge(2, 3) を取り消す
uf.same(0, 3)                 # -> False
uf.same(0, 2)                 # -> True
uf.rollback(s)                # snapshot の時点まで戻す
uf.same(0, 2)                 # -> False
uf.count                      # -> 3

odc = OfflineDynamicConnectivity(3)
qs = []
odc.add_edge(0, 1)
odc.query(); qs.append((0, 1))     # この時点の状態について質問
odc.add_edge(1, 2)
odc.query(); qs.append((0, 2))
odc.remove_edge(0, 1)
odc.query(); qs.append((0, 2))
ans = [None] * len(qs)
def f(uf, i):                 # 質問 i の時点のグラフを表す uf が渡される
    a, b = qs[i]
    ans[i] = uf.same(a, b)
odc.run(f)
ans                           # -> [True, True, False]
```

**注意**
- `undo()` は、何も繋がらなかった `merge` も 1 回として数える。
- 経路圧縮をしないので、通常の Union-Find より遅い。
- `OfflineDynamicConnectivity` は `add_edge` / `remove_edge` / `query` を時系列順に呼ぶ。`remove_edge` は存在する辺に対してのみ。多重辺可。
- `f` の中で `uf.merge` した場合は、必ず `undo` / `rollback` で戻すこと。

## segtree.py — セグメント木

1 点更新・区間積の基本のセグ木。区間最小・区間和・区間 gcd や、セグ木上の二分探索に使う。

| 操作 | 計算量 |
|---|---|
| `SegTree(op, e, n または 配列)` | O(N) |
| `set(p, x)` / `prod(l, r)` | O(log N) |
| `get(p)` / `all_prod()` | O(1) |
| `max_right(l, f)` / `min_left(r, f)` | O(log N) |

```python
seg = SegTree(min, 10**18, [3, 1, 4, 1, 5])
seg.prod(1, 4)                # -> 1
seg.set(1, 9)                 # a = [3, 9, 4, 1, 5]
seg.prod(0, 3)                # -> 3

s = SegTree(lambda a, b: a + b, 0, [3, 1, 4, 1, 5])
s.all_prod()                  # -> 14
s.max_right(0, lambda v: v <= 8)   # -> 3   a[0..3) の和 8 までは条件を満たす
s.min_left(5, lambda v: v <= 6)    # -> 3   a[3..5) の和 6 までは条件を満たす
```

**注意**
- 区間は半開区間 `[l, r)`。`l == r` なら `e` を返す。
- `op` は結合則を満たせばよい（可換でなくてよい）。
- `max_right` / `min_left` に渡す `f` は単調で、`f(e)` が True であること。
- PyPy 3.11 で N=Q=2×10^5 の更新＋区間 min が 0.6 秒程度。

## segtree_beats.py — Segment Tree Beats

区間 chmin / chmax / 加算 / 代入と、区間の和・最大・最小を扱う。

| 操作 | 計算量 |
|---|---|
| `SegTreeBeats(配列)` | O(N) |
| `chmin` / `chmax` / `add` / `update`（すべて `(l, r, x)`） | ならし O(log² N)（加算を使わなければ O(log N)） |
| `sum(l, r)` / `max(l, r)` / `min(l, r)` | O(log N) |

```python
seg = SegTreeBeats([1, 5, 3, 8, 2])
seg.chmin(0, 5, 4)            # a[i] = min(a[i], 4)   a = [1, 4, 3, 4, 2]
seg.sum(0, 5)                 # -> 14
seg.chmax(0, 3, 3)            # a[i] = max(a[i], 3)   a = [3, 4, 3, 4, 2]
seg.sum(0, 5)                 # -> 16
seg.add(1, 4, 10)             # a[i] += 10            a = [3, 14, 13, 14, 2]
seg.max(0, 5)                 # -> 14
seg.min(1, 4)                 # -> 13
seg.update(0, 2, 0)           # a[i] = 0              a = [0, 0, 13, 14, 2]
seg.sum(0, 5)                 # -> 29
```

**注意**
- 引数は配列のみ（長さだけの指定は不可）。
- 値の絶対値は `INF = 2**61` 未満であること。空区間の `max` は `-INF`、`min` は `INF`。
- PyPy 3.11 で N=Q=2×10^5 が 2 秒程度。制限 2 秒の問題では危うい。

## slope_trick.py — Slope Trick

傾きが整数の区分線形な凸関数を、傾きが変わる点の多重集合で管理する。`|x - a|` を足していく DP の高速化に使う。

| 操作 | 計算量 |
|---|---|
| `add_abs(a)` / `add_x_minus_a(a)` / `add_a_minus_x(a)` | O(log N) |
| `query()` / `add_const(a)` / `clear_left()` / `clear_right()` / `shift(a, b)` | O(1) |
| `eval(x)` | O(N) |

```python
st = SlopeTrick()             # f(x) = 0
st.add_abs(1)                 # f(x) += |x - 1|
st.add_abs(5)
st.add_abs(9)
st.query()                    # -> (8, 5, 5)   (最小値, 最小をとる x の左端, 右端)
st.eval(0)                    # -> 15
st.shift(2)                   # f(x) = f(x - 2)   （右に 2 平行移動）
st.query()                    # -> (8, 7, 7)
st.clear_right()              # f(x) = min_{y <= x} f(y)   （右側を平らにする）
st.eval(100)                  # -> 8
```

**注意**
- `shift(a, b)` は `f(x) = min_{x-b <= y <= x-a} f(y)`（`a <= b`）。引数 1 つなら平行移動。
- `query()` の左端・右端は、無限に続くときは `-INF` / `INF` になる。
- `eval` は O(N) なので、多用しない。

## sorted_multiset.py — 順序付き多重集合・順序付き集合

C++ の `std::multiset` / `std::set` の代わり。値の追加・削除、k 番目、前後の値の検索ができる。

| 操作 | 計算量 |
|---|---|
| `SortedMultiset(iterable)` | O(N log N) |
| `add(x)` / `discard(x)` / `x in s` | ならし O(√N) |
| `s[k]` / `pop(k)` | O(√N) |
| `lt` / `le` / `gt` / `ge` / `index` / `index_right` / `count` | O(√N) |

```python
s = SortedMultiset([3, 1, 4, 1, 5])
s.add(2)
list(s)                       # -> [1, 1, 2, 3, 4, 5]
s.count(1)                    # -> 2
s[2]                          # -> 2      k 番目（0-indexed）
s.ge(3)                       # -> 3      3 以上の最小
s.gt(3)                       # -> 4      3 より大きい最小
s.lt(1)                       # -> None   無ければ None
s.index(3)                    # -> 3      3 より小さい要素の個数
s.index_right(1)              # -> 2      1 以下の要素の個数
s.discard(1)                  # -> True   1 個だけ削除
s.pop()                       # -> 5      最大値を削除して返す
s.pop(0)                      # -> 1      最小値を削除して返す
len(s)                        # -> 3

SortedSet([2, 2, 7]).add(2)   # -> False  既にあれば何もしない
```

**注意**
- 計算量は O(√N) だが実測は速い。PyPy 3.11 で 2×10^5 件の追加・検索・削除が 0.6 秒程度。
- `SortedSet` は重複を許さない版で、使い方は同じ。

## sparse_table.py — Sparse Table / Disjoint Sparse Table

更新のない配列に対する区間積を O(1) で答える。クエリが非常に多い区間 min / max / gcd に使う。

| 操作 | 計算量 |
|---|---|
| `SparseTable(a, op=min)` / `DisjointSparseTable(a, op)` | O(N log N) |
| `prod(l, r)` | O(1) |

```python
a = [3, 1, 4, 1, 5, 9]
SparseTable(a).prod(2, 5)                 # -> 1   既定は min
SparseTable(a, max).prod(0, 3)            # -> 4
DisjointSparseTable(a, lambda x, y: x + y).prod(1, 5)   # -> 11
```

**注意**
- `prod(l, r)` は `l < r` であること（空区間は不可）。
- `SparseTable` の `op` は冪等（`op(x, x) == x`）であること：min、max、gcd、and、or など。和や積には `DisjointSparseTable` を使う。

## sqrt_decomposition.py — 平方分割（雛形）

配列を幅 √N のブロックに分けて区間積を求める。「ブロックごとにソート列を持つ」など、セグ木に載らない処理へ書き換えるための土台。

| 操作 | 計算量 |
|---|---|
| `SqrtDecomposition(op, e, n または 配列, inv=None)` | O(N) |
| `set(k, x)` / `add(k, x)` | `inv` ありなら O(1)、無ければ O(√N) |
| `get(k)` | O(1) |
| `prod(l, r)` | O(√N) |

```python
sd = SqrtDecomposition(lambda a, b: a + b, 0, [1, 2, 3, 4, 5], inv=lambda x: -x)
sd.prod(1, 4)                 # -> 9
sd.set(2, 10)                 # a = [1, 2, 10, 4, 5]
sd.prod(0, 5)                 # -> 22
sd.add(0, 5)                  # a[0] = op(a[0], 5)
sd.get(0)                     # -> 6

SqrtDecomposition(min, 10**18, [5, 2, 7]).prod(0, 3)   # -> 2   inv なし
```

**注意**
- セグ木で書けるものはセグ木の方が速い。
- `add` は `op` が可換のときだけ使う。`inv` は `op` に逆元があるときだけ渡す。

## swag.py — Sliding Window Aggregation・スライド最小値

`SWAG` はキューの中身全体の積をならし O(1) で求める（逆元不要）。尺取り法で区間 gcd などを持つときに使う。`sliding_window_min` は固定長の窓の最小値を O(N) で求める。

| 操作 | 計算量 |
|---|---|
| `push(x)` / `pop()` / `prod()` | ならし O(1) |
| `sliding_window_min(a, k, is_min=True)` | O(N) |

```python
q = SWAG(min, 10**18)
q.push(3)
q.push(1)
q.push(4)
q.prod()                      # -> 1
q.pop()                       # 先頭の 3 を削除
q.pop()                       # 先頭の 1 を削除
q.prod()                      # -> 4
len(q)                        # -> 1

sliding_window_min([3, 1, 4, 1, 5, 9], 3)                 # -> [1, 1, 1, 1]
sliding_window_min([3, 1, 4, 1, 5, 9], 3, is_min=False)   # -> [4, 4, 5, 9]
```

**注意**
- `pop()` は値を返さない。
- `op` は結合則を満たせばよい（可換でなくてよい）。空のときの `prod()` は `e`。
- 両端から出し入れしたいときは `deque_swag.py` を使う。

## treap.py — 暗黙キー Treap

列の途中への挿入・削除、区間反転、区間積ができる平衡二分木。

| 操作 | 計算量 |
|---|---|
| `ImplicitTreap(op, e, 初期配列)` | O(N log N) |
| `insert(k, x)` / `append(x)` / `erase(k)` | 期待 O(log N) |
| `get(k)` / `t[k]` / `set(k, x)` | 期待 O(log N) |
| `prod(l, r)` / `reverse(l, r)` / `rotate(l, m, r)` | 期待 O(log N) |
| `to_list()` | O(N) |

```python
t = ImplicitTreap(lambda a, b: a + b, 0, [1, 2, 3, 4, 5])
t.reverse(1, 4)               # a[1..4) を反転
t.to_list()                   # -> [1, 4, 3, 2, 5]
t.insert(0, 9)                # 位置 0 の直前に挿入
t.erase(2)                    # -> 4     位置 2 を削除して返す
t.to_list()                   # -> [9, 1, 3, 2, 5]
t.prod(1, 4)                  # -> 6
t.rotate(0, 2, 5)             # a[2] が先頭に来るよう左回転
t.to_list()                   # -> [3, 2, 5, 9, 1]
t[0]                          # -> 3
t.set(0, 7)
t.all_prod()                  # -> 24
len(t)                        # -> 5
```

**注意**
- PyPy でも非常に重い。反転＋区間積が各 2×10^5 回で 8 秒程度。反転や挿入が不要ならセグ木・BIT を使う。
- 区間積が不要なら `ImplicitTreap(data=初期配列)` と書ける。
- `op` は可換でなくてよい。

## union_find.py — Union-Find

連結成分の併合と判定。

| 操作 | 計算量 |
|---|---|
| `merge(a, b)` / `same(a, b)` / `leader(a)` / `size(a)` | ならし O(α(N)) |
| `count`（属性） | O(1) |
| `groups()` | O(N) |

```python
uf = UnionFind(5)
uf.merge(0, 1)                # -> True   新たに繋がった
uf.merge(1, 2)
uf.merge(0, 2)                # -> False  既に同じ成分
uf.same(0, 2)                 # -> True
uf.size(0)                    # -> 3
uf.count                      # -> 3      連結成分の個数
uf.groups()                   # -> [[0, 1, 2], [3], [4]]
```

**注意**
- `count` はメソッドではなく属性。
- PyPy 3.11 で N=10^6、`merge` 10^6 回が 0.4 秒程度。

## wavelet_matrix.py — Wavelet Matrix

更新のない配列に対して、区間の k 番目の値、値の範囲に入る個数や和を求める。

| 操作 | 計算量 |
|---|---|
| `WaveletMatrix(a, with_sum=False)` | O(N log N) |
| `kth_smallest(l, r, k)` / `kth_largest(l, r, k)` | O(log N) |
| `range_freq(l, r, lo, hi)` / `count_less(l, r, x)` / `rank(l, r, x)` | O(log N) |
| `prev_value(l, r, x)` / `next_value(l, r, x)` / `access(i)` | O(log N) |
| `sum_smallest` / `sum_largest` / `sum_less` / `range_sum`（`with_sum=True`） | O(log N) |

```python
a = [5, -2, 9, 5, 10**12, 0]
wm = WaveletMatrix(a, with_sum=True)
wm.access(2)                  # -> 9
wm.kth_smallest(0, 6, 1)      # -> 0      1 番目（0-indexed）に小さい値
wm.kth_largest(1, 5, 0)       # -> 1000000000000
wm.range_freq(0, 6, 0, 6)     # -> 3      0 <= v < 6 の個数
wm.count_less(0, 4, 5)        # -> 1      5 未満の個数
wm.rank(0, 6, 5)              # -> 2      5 の個数
wm.prev_value(0, 6, 5)        # -> 0      5 未満の最大値
wm.next_value(0, 6, 6)        # -> 9      6 以上の最小値
wm.sum_smallest(0, 6, 3)      # -> 3      小さい方から 3 個の和
wm.range_sum(0, 6, 5, 10)     # -> 19     5 <= v < 10 の値の和
```

**注意**
- 値は任意の整数でよい（内部で座標圧縮するので、負数や巨大な値もそのまま渡せる）。
- 和のクエリは `with_sum=True` を指定したときだけ使える（メモリと構築時間が約 2 倍）。
- k は 0-indexed。`prev_value` / `next_value` は該当が無ければ `None`。
- PyPy 3.11 で N=Q=2×10^5 の構築＋k 番目＋個数が 1 秒程度。

## weighted_union_find.py — 重み（ポテンシャル）付き Union-Find

「`weight[b] - weight[a] = w`」という情報を追加していき、2 頂点の差を答える。矛盾の検出にも使う。

| 操作 | 計算量 |
|---|---|
| `merge(a, b, w)` / `same(a, b)` / `diff(a, b)` / `size(a)` | ならし O(α(N)) |

```python
uf = WeightedUnionFind(4)
uf.merge(0, 1, 3)             # -> True   weight[1] - weight[0] = 3
uf.merge(1, 2, 4)             # -> True   weight[2] - weight[1] = 4
uf.diff(0, 2)                 # -> 7      weight[2] - weight[0]
uf.diff(2, 0)                 # -> -7
uf.merge(0, 2, 5)             # -> False  既存の情報（差は 7）と矛盾
uf.same(0, 3)                 # -> False  差が確定していない
uf.size(0)                    # -> 3
```

**注意**
- `merge` の戻り値は「矛盾しなければ True」。通常の Union-Find の「新たに繋がったら True」とは意味が違う。
- `diff(a, b)` は `same(a, b)` が True のときだけ有効。
- 重みが mod 上の値や xor のときは、ソース中の `+` `-` を書き換えて使う。
