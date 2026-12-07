# その他（py/misc）

コード例は、対象ファイルの中身を貼り付けた後にそのまま動く形で書いている（`# ->` は結果）。

| ファイル | ひとこと説明 |
|---|---|
| [bit_dp.py](#bit_dppy--bit-全探索bitdp-の道具) | 部分集合列挙、TSP、彩色数、最大独立集合 |
| [bootstrap.py](#bootstrappy--再帰を非再帰で動かすデコレータ) | 再帰のまま書いた DFS を深さ 10^6 でも落とさない |
| [compress.py](#compresspy--座標圧縮) | 座標圧縮 |
| [geometry.py](#geometrypy--整数幾何) | 外積、線分交差、凸包、偏角ソート（誤差なし） |
| [grid.py](#gridpy--グリッド) | グリッド BFS、回転・転置 |
| [parallel_binary_search.py](#parallel_binary_searchpy--並列二分探索) | 「初めて条件を満たすのは何手目か」を全質問まとめて |
| [stress_test.py](#stress_testpy--ストレステスト) | 解答と愚直解をランダム入力で突き合わせる |
| [template.py](#templatepy--提出テンプレート) | 高速入力などの提出テンプレ |

## bit_dp.py — bit 全探索・bitDP の道具

部分集合の列挙と、N が小さいときの定番問題（TSP・彩色数・最大独立集合・最大クリーク）。

| 関数 | 計算量 | N の目安 |
|---|---|---|
| `subsets(mask)` / `supersets(mask, n)` / `combinations_mask(n, k)` | 列挙する個数に比例 | — |
| `tsp(dist, start=0, cycle=True)` / `tsp_table(dist, start=0)` | O(2^N N^2) | 17 程度 |
| `chromatic_number(n, edges)` | O(2^N N) | 20 程度 |
| `max_independent_set(n, edges)` / `max_clique(n, edges)` | 分枝限定（最悪 O(1.38^N) 程度） | 40 程度 |

```python
list(subsets(0b101))               # -> [5, 4, 1, 0]          部分集合を大きい順（自身と 0 を含む）
list(supersets(0b001, 3))          # -> [1, 3, 5, 7]          mask を含む集合を小さい順
list(combinations_mask(4, 2))      # -> [3, 5, 6, 9, 10, 12]  要素数ちょうど k の集合

dist = [[0, 2, 9, 10], [1, 0, 6, 4], [15, 7, 0, 8], [6, 3, 12, 0]]
tsp(dist)                          # -> 21   0 から出て全頂点を回って 0 に戻る
tsp(dist, cycle=False)             # -> 16   戻らない（どこで終わってもよい）
tsp_table(dist)[0b1111 * 4 + 2]    # -> 18   dp[S * n + v]: 集合 S を訪れて今 v にいる最小コスト

edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]   # 5 頂点の閉路
chromatic_number(5, edges)         # -> 3
max_independent_set(5, edges)      # -> [0, 2]   頂点のリスト（サイズは len）
max_clique(4, [(0, 1), (1, 2), (0, 2), (2, 3)])   # -> [0, 1, 2]
```

**注意**
- `tsp` は不可能なら `INF`（`1 << 60`）を返す。行けない辺は `dist` に `INF` 以上を入れる。
- `chromatic_number` は包除の個数を mod で数えているので、ごく小さい確率で誤判定があり得る。
- `max_independent_set` は再帰実装だが、深さは N 以下。
- PyPy の実測: `tsp` N=17 で約 0.2 秒、`chromatic_number` N=20 で約 0.1 秒。
- 部分集合の部分集合を回す定番ループ（合計 O(3^N)）は、関数を使わずファイル冒頭の docstring のイディオムを直接書く方が速い。

## bootstrap.py — 再帰を非再帰で動かすデコレータ

再帰のまま書いた DFS・木 DP・メモ化再帰を、ジェネレータを使ってスタックオーバーフローさせずに動かす。
書き換えは3か所: `@bootstrap` を付ける／再帰呼び出し `f(x)` を `(yield f(x))` に／`return v` を `yield v` に。

```python
g = [[1, 2], [0, 3], [0], [1]]     # 木の隣接リスト
size = [0] * 4

@bootstrap
def dfs(v, p):
    res = 1
    for c in g[v]:
        if c != p:
            res += yield dfs(c, v)     # 再帰呼び出しには yield を付ける
    size[v] = res
    yield res                          # return の代わりに yield

dfs(0, -1)     # -> 4
size           # -> [4, 2, 1, 1]

@bootstrap
def depth(v):                          # 深さ 10^6 でも落ちない
    if v == 10 ** 6:
        yield 0
        return                         # 途中で抜けるときは yield の直後に return
    yield (yield depth(v + 1)) + 1

depth(0)       # -> 1000000
```

**注意**
- どの経路でも、関数を抜ける前に必ず `yield 値` を1回実行する。値を返さない関数でも最後に `yield` が要る。
- 戻り値を使わない再帰呼び出しにも `yield` が必要（付け忘れると何も実行されない）。
- `@bootstrap` 付きの関数どうしの相互再帰も動くが、互いの呼び出しにも必ず `yield` を付ける。
- 速度は素の再帰より少し遅い程度。最速にしたいなら自前のスタックで非再帰に書く。

## compress.py — 座標圧縮

値を「小さい方から何番目か」に置き換える。O(N log N)。

```python
compress([30, 10, 30, 20])              # -> ([2, 0, 2, 1], [10, 20, 30])   (圧縮後, 値のリスト)
compress_many([5, 100], [100, 7])       # -> ([[0, 2], [2, 1]], [5, 7, 100])   複数の列を同じ座標系で

c = Compress([30, 10, 30, 20])          # 後から任意の値の位置を調べたいとき
c.vals                                  # -> [10, 20, 30]
len(c)                                  # -> 3
c.index(20)                             # -> 1   登録済みの値の番号
c.lower(15)                             # -> 1   15 未満の値の種類数（= 15 以上で最小の値の番号）
c.upper(20)                             # -> 2   20 以下の値の種類数
c[2]                                    # -> 30  番号から元の値
```

**注意**
- `c.index(x)` は x が登録済みであることが前提。未登録かもしれない値には `lower` / `upper` を使う。

## geometry.py — 整数幾何

点を `(x, y)` のタプルで表す整数幾何。すべて整数演算なので誤差が出ない。

| 関数 | 内容 |
|---|---|
| `cross(o, a, b)` / `dot(o, a, b)` / `dist2(a, b)` | 外積・内積・距離の2乗 |
| `ccw(a, b, c)` | +1: 反時計回り / -1: 時計回り / 0: 一直線 |
| `on_segment(a, b, p)` / `segments_intersect(a, b, c, d)` | 線分上にあるか／線分どうしが共有点を持つか |
| `convex_hull(points, collinear=False)` | 凸包（反時計回り） O(N log N) |
| `polygon_area2(poly)` | 符号付き面積の2倍 |
| `point_in_polygon(poly, p)` | 2: 内部 / 1: 境界上 / 0: 外部 O(N) |
| `angle_sort(points, origin=(0, 0))` | 偏角 [0, 2π) の昇順 |
| `convex_diameter2(hull)` | 凸多角形の最遠点対の距離の2乗 O(N) |
| `lattice_points_on_segment(a, b)` | 線分上の格子点の個数（端点を含む） |

```python
cross((0, 0), (1, 0), (0, 1))                              # -> 1（正なら反時計回り）
ccw((0, 0), (1, 0), (1, 1)), ccw((0, 0), (1, 0), (2, 0))   # -> (1, 0)
segments_intersect((0, 0), (2, 2), (0, 2), (2, 0))         # -> True
on_segment((0, 0), (4, 4), (2, 2))                         # -> True

pts = [(0, 0), (2, 0), (2, 2), (0, 2), (1, 1), (1, 0)]
h = convex_hull(pts)                 # -> [(0, 0), (2, 0), (2, 2), (0, 2)]
convex_hull(pts, collinear=True)     # -> [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)]   辺上の点も含める
polygon_area2(h)                     # -> 8（面積 4 の2倍）
point_in_polygon(h, (1, 1)), point_in_polygon(h, (2, 1)), point_in_polygon(h, (3, 1))   # -> (2, 1, 0)
convex_diameter2(h)                  # -> 8
angle_sort([(0, -1), (-1, 0), (1, 1), (1, 0)])   # -> [(1, 0), (1, 1), (-1, 0), (0, -1)]
lattice_points_on_segment((0, 0), (4, 6))        # -> 3
```

**注意**
- 座標は整数であること（小数を渡すと誤差なしの保証がなくなる）。
- `segments_intersect` は端点で接する場合も True。
- `convex_hull` は重複点を除き、始点は x 最小のうち y 最小の点。
- `point_in_polygon` は単純多角形なら凸でなくてよい。
- 面積は2倍の値で返る（割り算で小数にしないため）。

## grid.py — グリッド

グリッド上の BFS と、回転・転置などの変形。グリッドは文字列のリストでも、リストのリストでもよい。

```python
grid = ["S.#",
        "..#",
        "#.G"]
grid_bfs(grid, (0, 0))                   # -> [[0, 1, -1], [1, 2, -1], [-1, 3, 4]]   到達不能は -1
grid_bfs(grid, [(0, 0), (2, 2)])[1][1]   # -> 2   多始点
grid_bfs(grid, (0, 0), dirs=DIR8)[2][2]  # -> 2   8 近傍
grid_find(grid, "G")                     # -> (2, 2)（無ければ None）
grid_find_all(grid, "#")                 # -> [(0, 2), (1, 2), (2, 0)]

g = ["ab", "cd", "ef"]
rotate_cw(g)       # -> ['eca', 'fdb']         時計回りに 90 度
rotate_ccw(g)      # -> ['bdf', 'ace']         反時計回りに 90 度
rotate_180(g)      # -> ['fe', 'dc', 'ba']
transpose(g)       # -> ['ace', 'bdf']
flip_h(g)          # -> ['ba', 'dc', 'fe']     左右反転
flip_v(g)          # -> ['ef', 'cd', 'ab']     上下反転
rotate_cw([[1, 2], [3, 4]])   # -> [[3, 1], [4, 2]]   リストのリストならリストのリストで返る
```

**注意**
- 壁の文字は `wall="#"` で変えられる。
- `grid_bfs` の戻り値は2次元リスト `dist[i][j]`。
- `DIR4` / `DIR8` は `(di, dj)` のタプル。自前のループでも使える。

## parallel_binary_search.py — 並列二分探索

「操作を 0, 1, ..., m-1 の順に適用していく。質問 i の条件が初めて成り立つのは何個適用した後か」を、
全質問まとめて求める雛形。データ構造の初期化・適用・判定を関数で渡す。

| 引数 | 意味 |
|---|---|
| `q`, `m` | 質問の個数、操作の個数 |
| `init()` | データ構造を「何も適用していない状態」に戻す |
| `apply(t)` | t 番目（0-indexed）の操作を適用する |
| `check(i)` | 今の状態で質問 i の条件が成り立つか |

```python
# 辺を順に追加していき、qa[i] と qb[i] が初めて連結になるのは何本目の後か
n = 4
edges = [(0, 1), (2, 3), (1, 2)]
qa = [0, 0, 2, 1]
qb = [1, 3, 3, 1]
par = []

def find(x):
    while par[x] != x:
        x = par[x]
    return x

def init():
    par[:] = range(n)

def apply(t):
    u, v = edges[t]
    par[find(u)] = find(v)

def check(i):
    return find(qa[i]) == find(qb[i])

parallel_binary_search(len(qa), len(edges), init, apply, check)   # -> [1, 3, 2, 0]
```

**注意**
- 戻り値は「条件が成り立つ最小の適用個数」（0〜m）。m 個すべて適用しても成り立たなければ **m + 1**。
- `check` は操作を進めると False → True に1回だけ変わる（単調）こと。
- `init` は約 log2(m) + 2 回、`apply` は各回 m 回まで、`check` は各回 q 回呼ばれる。全体で O((m + q) log m) 回。
- 実戦では `find` の代わりに `ds/union_find.py` の `UnionFind` を `init` の中で作り直すのが普通。

## stress_test.py — ストレステスト

解答と愚直解にランダムな入力を流し、出力が食い違う最初のケースを探すコマンドラインスクリプト。
貼り付けて使うライブラリではなく、手元でそのまま実行する。

```
python3 py/misc/stress_test.py 解答.py 愚直.py 生成器.py [オプション]
```

| オプション | 意味 | 既定 |
|---|---|---|
| `--n 回数` | 試す回数 | 1000 |
| `--seed 開始値` | 最初のシード（以降 +1 ずつ） | 0 |
| `--timeout 秒` | 1回の実行の制限時間 | 10 |
| `--pypy [パス]` | 解答を PyPy で実行する | 使わない |
| `--out DIR` | 反例の保存先（`in.txt` / `out_sol.txt` / `out_naive.txt`） | `stress_fail` |
| `--exact` | 行末の空白だけ無視して行単位で厳密に比較 | トークン単位で比較 |

生成器は「シード（整数）を第1引数に受け取り、入力を標準出力に書く」スクリプト:

```python
import random
import sys

random.seed(int(sys.argv[1]))
n = random.randint(1, 8)
a = [random.randint(1, 10) for _ in range(n)]
print(n)
print(*a)
```

解答を AtCoder と同じ PyPy 3.11 で動かす例:

```
python3 py/misc/stress_test.py sol.py naive.py gen.py --n 500 \
    --pypy /home/unka/AtCoder/pypy/pypy3.11-v7.3.20-linux64/bin/pypy3
```

反例が見つかると、入力と両方の出力を表示して保存し、終了コード 1 で止まる:

```
反例を発見: 出力が不一致 (WA)（seed = 0, 1 ケース目）
---- 入力 ----
7
7 1 5 9 8 7 5
---- 解答の出力 ----
10
---- 愚直解の出力 ----
9
```

**注意**
- `--pypy` のパスを省略すると環境変数 `PYPY3`、無ければ `pypy3` コマンドを使う。このマシンの `pypy3` は 3.6 系で
  ライブラリの構文が通らないので、上のようにパスを渡すか `export PYPY3=/home/unka/AtCoder/pypy/pypy3.11-v7.3.20-linux64/bin/pypy3` を設定する。
- `--pypy` は位置引数（3つのファイル）の**後ろ**に書く。前に書くと次のファイル名をパスとして食べてしまう。
- PyPy で動くのは解答だけ。愚直解と生成器は、このスクリプトを実行している Python で動く。
- 実行時エラーとタイムアウトも反例として検出する。
- 比較は出力の一致だけ。答えが複数ありうる問題（構築など）には使えない（判定処理を自分で書く必要がある）。
- 反例は小さいほど調べやすい。まず n も値も小さい範囲で回す。

## template.py — 提出テンプレート

PyPy 前提の提出用テンプレート。ファイルをコピーして `main()` の中に解答を書く。

| 部分 | 内容 |
|---|---|
| `input = sys.stdin.readline` | 高速入力への差し替え |
| 再帰対策（コメントアウト） | `setrecursionlimit` と `pypyjit` の設定。再帰 DFS を書くときだけ有効にする |
| `bootstrap`（コメントアウト） | 再帰を非再帰で動かすデコレータ（[bootstrap.py](#bootstrappy--再帰を非再帰で動かすデコレータ) の短縮版） |
| `INF` / `MOD` | `1 << 60` と `998244353`（`10 ** 9 + 7` はコメントで切り替え） |
| `II()` / `MI()` / `LI()` / `LI1()` | 整数1個／複数個／リスト／1-indexed を 0-indexed に直したリスト |
| `SI()` / `LLI(n)` | 文字列1行（改行を除く）／n 行の整数リスト |
| `read_graph(n, m, directed=False, weighted=False, base=1)` | m 本の辺を読んで隣接リストを返す |
| 一括読み込み（コメントアウト） | 入力が 10^6 個以上の整数のとき用 |
| `main()` | ここに解答を書く |

```python
def main():
    n, m = MI()
    g = read_graph(n, m)             # g[u] = [v, ...]（weighted=True なら [(v, w), ...]）
    a = LI()
    s = SI()
    out = []
    for v in range(n):
        out.append(len(g[v]))
    print("\n".join(map(str, out)))  # 出力はまとめて1回で
```

**注意**
- `input` を `readline` に差し替えているので、文字列を読むと末尾に改行が付く。`SI()` か `input().rstrip()` を使う。
- PyPy で速く書くコツ（ファイル冒頭にも記載）: 処理を `main()` に入れる、2次元配列は1次元に潰す、
  dict / set のキーにタプルを使わず整数に潰す、出力はリストに溜めて最後に `join` する。
- 深さが 10^5 を超える DFS は非再帰で書くか、`bootstrap` を使う。
