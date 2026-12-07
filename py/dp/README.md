# DP（py/dp）

コード例は、対象ファイルの中身を貼り付けた後にそのまま動く形で書いている（`# ->` は結果）。

| ファイル | ひとこと説明 |
|---|---|
| [alien_dp.py](#alien_dppy--alien-dpラグランジュ緩和) | 「ちょうど K 個」の制約を二分探索で外す |
| [digit_dp.py](#digit_dppy--桁dp) | 0 以上 N 以下で条件を満たす数の個数・最大値 |
| [garsia_wachs.py](#garsia_wachspy--garsia-wachs隣接併合の最小コスト) | 隣り合う2つを併合していく最小コスト |
| [knuth_optimization.py](#knuth_optimizationpy--knuth-yao-の高速化) | 区間 DP を O(N^3) から O(N^2) に |
| [lcs.py](#lcspy--lcs最長共通部分列) | 最長共通部分列の長さと復元 |
| [lis.py](#lispy--lis最長増加部分列) | 最長増加部分列の長さと復元 |

## alien_dp.py — Alien DP（ラグランジュ緩和）

「ちょうど k 個使う」制約付きの最適値 f(k) を、「1個使うごとにペナルティ λ を払う（個数は自由）」問題を
O(log(hi - lo)) 回解いて求める雛形。内側の DP は自分で書く。

| 引数 | 意味 |
|---|---|
| `k` | 使う個数 |
| `solve(λ)` | ペナルティ λ のもとで個数自由の問題を解き `(最適値, 個数)` を返す |
| `lo, hi` | λ の探索範囲（整数、両端含む） |
| `maximize` | 最大化なら True（そのとき solve は `max(スコア - λ * 個数)` を解く） |

```python
# 長さ n の列を「ちょうど k 個」の連続区間に分け、(区間和)^2 の総和を最小化
a = [3, 1, 4, 1, 5]
n = len(a)
s = [0]
for x in a:
    s.append(s[-1] + x)

def solve(lam):                       # min( コスト + lam * 区間数 ) と、そのときの区間数
    dp = [(0, 0)] + [None] * n
    for i in range(1, n + 1):
        best = None
        for j in range(i):
            cand = (dp[j][0] + (s[i] - s[j]) ** 2 + lam, dp[j][1] + 1)
            if best is None or cand < best:
                best = cand
        dp[i] = best
    return dp[n]

[alien_dp(k, solve, 0, s[n] ** 2) for k in range(1, n + 1)]   # -> [196, 100, 66, 58, 52]
```

**注意**
- f(k) が k について凸（最小化）／凹（最大化）であることが前提。成り立たないと誤答になる。
- **λ の範囲が狭いと、エラーにならず誤答になる**。f の隣り合う差の絶対値の最大を D として `lo = -D, hi = D` なら十分。
- f の値は整数であること（λ を整数で二分探索する）。
- 最適解が複数あるときに `solve` が返す個数は、どれでもよい。

## digit_dp.py — 桁DP

0 以上 n 以下の整数のうち、桁を上から読んで状態遷移させたときに受理されるものの個数（または評価値の最大）を求める。

| 関数 | 内容 |
|---|---|
| `digit_dp(n, init, trans, accept, base=10, mod=None, leading_zero=False)` | 0..n で受理される数の個数 |
| `count_range(l, r, init, trans, accept, ...)` | l..r での個数（`digit_dp(r) - digit_dp(l-1)`） |
| `digit_dp_max(n, init, trans, accept, base=10, width=None, leading_zero=False)` | 0..n での評価値の最大 |

- `trans(state, 桁)` は次の状態を返す。`None` を返すとその枝を打ち切る。状態は hashable なら何でもよい。
- `accept(state)` は最終状態を受理するかどうか。
- `digit_dp_max` の `trans(state, 桁, pos)` は `(次の状態, 加点)` を返す（`pos` は位。0 が最下位）。

```python
# 桁和がちょうど 5 の数（0 以上 100 以下）
trans = lambda st, x: st + x if st + x <= 5 else None
digit_dp(100, 0, trans, lambda st: st == 5)              # -> 6   (5, 14, 23, 32, 41, 50)
count_range(10, 100, 0, trans, lambda st: st == 5)       # -> 5

# 桁和が 3 の倍数の数（0 以上 10^18 以下）を mod で
digit_dp(10 ** 18, 0, lambda st, x: (st + x) % 3, lambda st: st == 0, mod=998244353)   # -> 238690300

# 0 を含まない数: 先頭のゼロで状態が変わる（打ち切られる）ので leading_zero=True が必要
nozero = lambda st, x: None if x == 0 else st
count_range(5, 100, 0, nozero, lambda st: True, leading_zero=True)   # -> 86（正しい）
count_range(5, 100, 0, nozero, lambda st: True)                      # -> -4（誤り）

# 桁和の最大（0 以上 328 以下）
digit_dp_max(328, 0, lambda st, x, pos: (0, x), lambda st: True)     # -> 20   (299)
```

**注意**
- **`leading_zero` の意味**: `False`（既定）では、n の桁数まで**上位のゼロも桁として `trans` に渡る**（5 は 3 桁なら 0, 0, 5）。
  `True` にすると先頭のゼロを飛ばし、最初の非ゼロの桁から `trans` に渡る。
- **`count_range` の落とし穴**: r と l-1 で桁数が違うので、先頭のゼロで状態が変わる `trans`（0 の個数を数える、0 を禁止する、
  桁数に依存する、など）では `leading_zero=True` を指定しないと差が正しく取れない。桁和のように 0 が無害なら既定のままでよい。
- `leading_zero=True` のとき、数 0 は `trans` を1回も通らず `accept(init)` で判定される（0 を除きたいなら自分で引く）。
- n < 0 のとき `digit_dp` は 0、`digit_dp_max` は `None` を返す。受理される数が無いときも `digit_dp_max` は `None`。
- 状態を dict で持つ汎用実装なので、状態数 × 桁数 × 基数が 10^6 を大きく超えると遅い。

## garsia_wachs.py — Garsia-Wachs（隣接併合の最小コスト）

順序付きの重み列に対し、「隣り合う2つを併合して1つにする（コスト = 2つの和）」を繰り返して1つにするときの
総コストの最小値を求める（最適な alphabetic binary tree）。区間 DP の O(N^3) より大幅に速い。

```python
garsia_wachs([3, 4, 5, 6])          # -> 36
garsia_wachs_depth([3, 4, 5, 6])    # -> (36, [2, 2, 2, 2])   各要素の深さ。総コスト = Σ a[i] * depth[i]
garsia_wachs([10, 1, 1, 10])        # -> 36
garsia_wachs([7])                   # -> 0（要素が 1 個以下なら 0）
```

**注意**
- list の挿入・削除を使うので最悪 O(N^2)。中身は memmove なので N = 2×10^5 程度なら実用的。
- 重みは非負であること。
- 併合できるのは**隣り合う**2つだけ（どの2つでも併合できるならハフマン符号で、heapq で解ける）。

## knuth_optimization.py — Knuth-Yao の高速化

`dp[i][j] = min_{i<k<j} (dp[i][k] + dp[k][j]) + cost(i, j)` の形の区間 DP を O(N^2) で計算する。
区間は半開区間 `[i, j)`、長さ 1 の区間は 0。

```python
a = [3, 4, 5, 6]
pre = [0]
for x in a:
    pre.append(pre[-1] + x)

dp = knuth_optimization(len(a), lambda i, j: pre[j] - pre[i])   # cost(i, j) = a[i:j] の和
dp[0][len(a)]                     # -> 36   全体をまとめる最小コスト
dp[0][2], dp[1][2]                # -> (7, 0)

dp, opt = knuth_optimization(len(a), lambda i, j: pre[j] - pre[i], need_opt=True)
opt[0][len(a)]                    # -> 2    [0, 4) の最適な分割位置 k（復元用）
```

**注意**
- cost が Monge（四辺形不等式）かつ区間の包含について単調であることが前提。**検査はしない**ので、満たさないと黙って誤答になる。
- dp は (n+1) × (n+1) の2次元リスト。N = 5000 程度までが目安（メモリと時間の両面）。

## lcs.py — LCS（最長共通部分列）

2つの列の最長共通部分列。O(NM)。文字列でもリストでもよい。

| 関数 | 戻り値 | メモリ |
|---|---|---|
| `lcs_length(s, t)` | 長さ | O(M) |
| `lcs(s, t)` | LCS を1つ（s が文字列なら文字列、そうでなければリスト） | O(NM) |
| `lcs_pairs(s, t)` | 対応する添字の組 `[(i, j), ...]`（`s[i] == t[j]`） | O(NM) |

```python
lcs_length("abcbdab", "bdcaba")     # -> 4
lcs("abcbdab", "bdcaba")            # -> 'bcba'
lcs_pairs("abcbdab", "bdcaba")      # -> [(1, 0), (2, 2), (3, 4), (5, 5)]
lcs([1, 2, 3, 4], [2, 4, 3, 4])     # -> [2, 3, 4]
```

**注意**
- LCS が複数あるとき、どれが返るかは実装依存（1つだけ返す）。
- 復元版はメモリ O(NM) を使う。N, M = 5000 程度まで。長さだけなら `lcs_length` を使う。

## lis.py — LIS（最長増加部分列）

最長増加部分列の長さ・復元・各位置を末尾とする長さ。O(N log N)。

```python
a = [3, 1, 4, 1, 5, 9, 2, 6]
lis_length(a)                          # -> 4
lis_length([1, 1, 2, 2])               # -> 2   狭義（既定）
lis_length([1, 1, 2, 2], strict=False) # -> 4   広義

idx = lis(a)                           # -> [1, 2, 4, 7]   添字のリスト（昇順）
[a[i] for i in idx]                    # -> [1, 4, 5, 6]
lis_ends(a)                            # -> [1, 1, 2, 1, 3, 4, 2, 4]   a[i] を末尾とする LIS の長さ
```

**注意**
- `lis` が返すのは値ではなく**添字**。
- 減少列がほしいときは a を反転するか、値を -1 倍する。
