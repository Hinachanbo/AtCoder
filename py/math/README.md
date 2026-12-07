# 数学（py/math）

各ファイルはコピペで単独動作する（標準ライブラリのみ）。mod の既定は 998244353。
コード例は「関数・クラスを貼り付け済み」の前提で、`# ->` が結果。速度の目安は PyPy 3.11 での実測。

| ファイル | 内容 |
|---|---|
| [arbitrary_mod_binomial.py](#arbitrary_mod_binomial) | 任意 mod の二項係数（Lucas、素数冪、CRT） |
| [berlekamp_massey.py](#berlekamp_massey) | 数列から線形漸化式を推定 |
| [bitwise_convolution.py](#bitwise_convolution) | xor / and / or 畳み込み、subset convolution |
| [bostan_mori.py](#bostan_mori) | 線形漸化式の第 N 項 |
| [combination.py](#combination) | 二項係数（階乗テーブル） |
| [convolution.py](#convolution) | NTT 畳み込み（998244353・任意 mod・mod なし） |
| [counting_sequences.py](#counting_sequences) | スターリング数・ベル数・分割数・ベルヌーイ数 |
| [fast_factorize.py](#fast_factorize) | Miller-Rabin と Pollard's rho（10^18 まで） |
| [fps.py](#fps) | 形式的冪級数（inv / log / exp / pow / sqrt など） |
| [int_util.py](#int_util) | 整数の平方根・k 乗根・二分探索・三分探索・有理数二分探索 |
| [lagrange_interpolation.py](#lagrange_interpolation) | ラグランジュ補間 |
| [matrix.py](#matrix) | 行列積・累乗・行列式・逆行列・連立方程式 |
| [mod_arith.py](#mod_arith) | 離散対数・mod 平方根・原始根・位数 |
| [monotone_minima.py](#monotone_minima) | Monotone Minima・分割統治 DP・凸な min-plus 畳み込み |
| [number_theory.py](#number_theory) | 拡張 GCD・逆元・CRT・floor_sum・商列挙 |
| [poly_extra.py](#poly_extra) | 多項式の総積・多点評価・補間・有理式の和 |
| [prime.py](#prime) | 篩・素因数分解・約数列挙・φ・μ・区間篩 |
| [prime_count.py](#prime_count) | 素数の個数 π(N)・素数の和・乗法的関数の和 |
| [set_power_series.py](#set_power_series) | 集合冪級数（inv / exp / log / 合成） |
| [xor_basis.py](#xor_basis) | XOR 基底 |
| [zeta_mobius.py](#zeta_mobius) | 高速ゼータ・メビウス変換、gcd / lcm 畳み込み |

<a id="arbitrary_mod_binomial"></a>
## arbitrary_mod_binomial.py — 任意 mod の二項係数

n が巨大（10^18 など）で、mod が小さい素数・素数冪・合成数のときの nCk。mod が大きい素数で n < mod なら `combination.py` を使う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `lucas(n, k, p)` | nCk mod p（p は小さい素数、前計算なし） | 1回 O(p + log_p n) |
| `PrimePowerBinomial(p, q=1)` / `.comb(n, k)` | nCk mod p^q | 前計算 O(p^q)、クエリ O(log_p n) |
| `ArbitraryModBinomial(m)` / `.comb(n, k)` | nCk mod m（m は任意の正整数） | 前計算 O(Σ p^q)、クエリ O(log n × 素因数の種類数) |

```python
lucas(10, 3, 7)                    # -> 1      （120 mod 7）
ppb = PrimePowerBinomial(2, 10)    # mod 2^10 = 1024
ppb.comb(100, 50)                  # -> 360
amb = ArbitraryModBinomial(1000)   # 1000 = 2^3 * 5^3
amb.comb(10, 3)                    # -> 120
amb.comb(100, 50)                  # -> 256
amb.comb(10**18, 5 * 10**17)       # -> 0
amb.comb(5, 7)                     # -> 0      （範囲外の k は 0）
```

**注意**
- m の素因数分解に現れる p^q ごとにサイズ p^q のテーブルを持つ。最大の p^q が 10^6〜10^7 程度までが実用範囲。
- `lucas` は呼ぶたびに O(p) かかる。何度も呼ぶなら `PrimePowerBinomial(p)` を使う。

<a id="berlekamp_massey"></a>
## berlekamp_massey.py — 線形漸化式の推定

数列の先頭の項から、それを満たす最短の線形漸化式を求める。「小さい入力を愚直に解いて、大きい n の答えを当てる」ときに使う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `berlekamp_massey(s, mod)` | `s[i] = c[0]*s[i-1] + ... + c[d-1]*s[i-d]` を満たす最短の `c` | O(N^2) |
| `guess_nth_term(s, n, mod)` | 漸化式を推定して第 n 項（0-indexed）を返す | O(N^2 + d^2 log n) |

```python
fib = [0, 1, 1, 2, 3, 5, 8, 13]
berlekamp_massey(fib)                     # -> [1, 1]
guess_nth_term(fib, 10)                   # -> 55
guess_nth_term(fib, 10**18)               # -> 23849548
berlekamp_massey([1, 2, 4, 8, 16], 10**9 + 7)   # -> [2]
```

**注意**
- mod は素数であること。
- 真の漸化式が d 項なら、先頭 2d 項以上を与えないと正しく復元できない。項数が足りなくてもエラーにはならず、誤った漸化式が返る。
- d が数千を超えるときは、推定した `c` を `bostan_mori.py` の `linear_recurrence` に渡す方が速い。

<a id="bitwise_convolution"></a>
## bitwise_convolution.py — ビット演算の畳み込み

添字の xor / and / or で畳み込む。配列長は 2^n で、a と b は同じ長さ。mod を省略すると mod を取らない整数で計算する。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `xor_convolution(a, b, mod=None)` | `c[k] = Σ_{i^j=k} a[i]*b[j]` | O(n 2^n) |
| `and_convolution(a, b, mod=None)` | `c[k] = Σ_{i&j=k} a[i]*b[j]` | O(n 2^n) |
| `or_convolution(a, b, mod=None)` | `c[k] = Σ_{i\|j=k} a[i]*b[j]` | O(n 2^n) |
| `subset_convolution(a, b, mod=None)` | `c[S] = Σ_{T⊆S} a[T]*b[S\T]` | O(n^2 2^n) |
| `walsh_hadamard(a, mod=None)` | アダマール変換（その場で書き換え） | O(n 2^n) |

```python
a = [1, 2, 3, 4]
b = [5, 6, 7, 8]
xor_convolution(a, b)               # -> [70, 68, 62, 60]
and_convolution(a, b)               # -> [103, 52, 73, 32]
or_convolution(a, b)                # -> [5, 28, 43, 184]
subset_convolution(a, b)            # -> [5, 16, 22, 60]
xor_convolution(a, b, 998244353)    # -> [70, 68, 62, 60]
walsh_hadamard([1, 2, 3, 4])        # -> [10, -2, -4, 0]
```

**注意**
- `walsh_hadamard` は引数を書き換える。2回かけると元の 2^n 倍になる（逆変換は自分で 2^n で割る）。
- mod 付きの `xor_convolution` は 2^n の逆元をフェルマーの小定理で求めるので、mod は奇素数であること（and / or / subset は任意の mod でよい）。
- 集合冪級数の exp / log が必要なら `set_power_series.py`。

<a id="bostan_mori"></a>
## bostan_mori.py — 線形漸化式の第 N 項

d 項間漸化式の第 N 項（N は 10^18 でもよい）、または有理式 P(x)/Q(x) の x^N の係数を求める。行列累乗 O(d^3 log N) より速い。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `linear_recurrence(a, c, n, mod)` | `a[i] = c[0]*a[i-1] + ... + c[d-1]*a[i-d]` の第 n 項（0-indexed） | O(M(d) log n) |
| `bostan_mori(p, q, n, mod)` | `[x^n] P(x)/Q(x)`（`q[0] != 0`） | O(M(d) log n) |

M(d) は多項式乗算のコスト。mod 998244353 で d が大きいときは NTT（O(d log d)）、それ以外は愚直（O(d^2)）。

```python
linear_recurrence([0, 1], [1, 1], 10)             # -> 55         （フィボナッチ）
linear_recurrence([0, 1], [1, 1], 10**18)         # -> 23849548
linear_recurrence([0, 1], [1, 1], 90, 10**9 + 7)  # -> 210345902
bostan_mori([0, 1], [1, -1, -1], 10)              # -> 55         （x / (1 - x - x^2)）
```

**注意**
- `a` は先頭 d 項以上を渡す（d = len(c)）。
- NTT が効くのは mod 998244353 のときだけ。他の mod は O(d^2 log n) なので d は数千まで。
- 目安: mod 998244353、d = 2^15、n = 10^18 で 1〜1.5 秒。
- 係数 `c` が分からないときは `berlekamp_massey.py` で推定する。

<a id="combination"></a>
## combination.py — 二項係数（階乗テーブル）

階乗と逆階乗を前計算して nCk を O(1) で求める。数え上げ問題の基本。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `Combination(n, mod)` | n 以下の階乗を前計算 | O(N) |
| `.comb(n, k)` / `.perm(n, k)` / `.homo(n, k)` | nCk / nPk / nHk（重複組合せ） | O(1) |
| `.fact[i]` / `.ifact[i]` / `.inv(i)` | i! / (i!)^-1 / i^-1 | O(1) |
| `.catalan(n)` | カタラン数 C(2n, n)/(n+1) | O(1) |
| `.multinomial(ks)` | 多項係数 (Σks)! / Π(k!) | O(len(ks)) |
| `.extend(n)` | テーブルを n まで伸ばす | O(N) |
| `comb_large_n(n, k, mod)` | n が巨大で k が小さいときの nCk | O(k) |
| `pascal_table(n, mod=None)` | パスカルの三角形 `c[i][j] = iCj` | O(N^2) |

```python
cmb = Combination(10**6)
cmb.comb(5, 2)                  # -> 10
cmb.comb(5, 7)                  # -> 0     （範囲外の k は 0）
cmb.perm(5, 2)                  # -> 20
cmb.homo(3, 2)                  # -> 6
cmb.catalan(4)                  # -> 14
cmb.multinomial([1, 2, 3])      # -> 60
cmb.comb(10**6, 5 * 10**5)      # -> 666172069
comb_large_n(10**18, 3)         # -> 730192422
pascal_table(4, 6)[4]           # -> [1, 4, 0, 4, 1]   （mod 6。素数でなくてよい）
```

**注意**
- mod は素数であること。n >= mod では階乗が 0 になり正しく求まらない（`arbitrary_mod_binomial.py` を使う）。
- テーブルの範囲を超える n を渡すと IndexError。`catalan(n)` は 2n まで、`homo(n, k)` は n+k-1 まで前計算が必要。
- `comb_large_n` は k < mod であること。

<a id="convolution"></a>
## convolution.py — 畳み込み（NTT）

`c[k] = Σ_{i+j=k} a[i]*b[j]` を O((N+M) log(N+M)) で求める。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `convolution(a, b)` | mod 998244353 | O(N log N) |
| `convolution_mod(a, b, mod)` | 任意 mod（10^9+7 など）。3つの素数で畳み込んで復元 | 約3倍遅い |
| `convolution_ll(a, b)` | mod を取らない整数の畳み込み（負の数も可） | 約3倍遅い |
| `butterfly(a)` / `butterfly_inv(a)` | 長さ 2 冪のリストをその場で NTT / 逆 NTT | O(N log N) |

```python
convolution([1, 2, 3], [4, 5])                                # -> [4, 13, 22, 15]
convolution([-1], [1])                                        # -> [998244352]
convolution_mod([10**9, 10**9], [10**9, 10**9], 10**9 + 7)    # -> [49, 98, 49]
convolution_ll([-1, 2], [3, -4])                              # -> [-3, 10, -8]
convolution([], [1])                                          # -> []
```

**注意**
- 入力は負の数や MOD 以上でもよい（内部で mod を取る）。結果の長さは `len(a) + len(b) - 1`。
- `convolution_ll` は結果の各要素の絶対値が約 2.9e25 未満であること。
- `convolution_mod` は mod が 2^31 未満程度、長さの和が 2^24 以下であること。
- `butterfly_inv` は 1/n 倍しない（`butterfly` → `butterfly_inv` で n 倍になる）。
- 目安: `convolution` 2^19 どうしで 0.3 秒、`convolution_mod` 2^18 どうしで 0.7 秒。

<a id="counting_sequences"></a>
## counting_sequences.py — 数え上げの数列

スターリング数・ベル数・分割数・ベルヌーイ数。mod 998244353 専用の高速版（NTT 内蔵）と、任意 mod の漸化式版がある。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `stirling1_row(n, signed=False)` | 第1種スターリング数 c(n, 0..n)（n 個を k 個の巡回列に分ける） | O(N log N) |
| `stirling2_row(n)` | 第2種スターリング数 S(n, 0..n)（n 個を k 個のグループに分ける） | O(N log N) |
| `bell_numbers(n)` | ベル数 B_0..B_n | O(N log N) |
| `partition_numbers(n)` | 分割数 p(0)..p(n) | O(N log N) |
| `bernoulli_numbers(n)` | ベルヌーイ数 B_0..B_n（B_1 = -1/2） | O(N log N) |
| `stirling1_table(n, mod)` / `stirling2_table(n, mod)` | `t[i][j]`（0 <= j <= i <= n、符号なし） | O(N^2) |
| `bell_numbers_mod(n, mod)` | ベル数（任意 mod） | O(N^2) |
| `partition_numbers_mod(n, mod)` | 分割数（任意 mod、五角数定理） | O(N√N) |
| `partition_table(n, m, mod)` | `t[i][j]` = i を j 個以下の正整数の和で表す方法の数 | O(NM) |

```python
stirling1_row(4)                 # -> [0, 6, 11, 6, 1]
stirling1_row(4, signed=True)    # -> [0, 998244347, 11, 998244347, 1]   （x(x-1)(x-2)(x-3) の係数）
stirling2_row(4)                 # -> [0, 1, 7, 6, 1]
bell_numbers(6)                  # -> [1, 1, 2, 5, 15, 52, 203]
partition_numbers(8)             # -> [1, 1, 2, 3, 5, 7, 11, 15, 22]
bernoulli_numbers(4)             # -> [1, 499122176, 166374059, 0, 565671800]   （1, -1/2, 1/6, 0, -1/30）
stirling2_table(4, 10**9 + 7)[4] # -> [0, 1, 7, 6, 1]
bell_numbers_mod(6, 100)         # -> [1, 1, 2, 5, 15, 52, 3]
partition_table(5, 3, 10**9)[5]  # -> [0, 1, 3, 5]
```

**注意**
- `*_row`・`bell_numbers`・`partition_numbers`・`bernoulli_numbers` は mod 998244353 固定。他の mod は `*_table` / `*_mod` を使う。
- `*_table` は三角形（`t[i]` の長さは i+1）。`partition_table` は長方形（(n+1) × (m+1)）。
- ファイル内の `convolution` や `fps_*` は内部用のコピー。FPS を使いたいときは `fps.py` を貼る。
- 目安: `stirling1_row` 2×10^5 で 0.5 秒、`bell_numbers` 2×10^5 で 0.3 秒、分割数・ベルヌーイ数 5×10^5 で各 1 秒以内。

<a id="fast_factorize"></a>
## fast_factorize.py — 高速素数判定・素因数分解

10^18 級の数の素数判定（Miller-Rabin）と素因数分解（Pollard's rho）。n < 2^64 で決定的に正しい。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `is_prime(n)` | 素数判定 | O(log^2 N) 程度 |
| `factorize(n)` | 素因数を重複込みで昇順に返す | 期待 O(N^(1/4)) |
| `factorize_pairs(n)` | `[(素因数, 指数), ...]` | 同上 |
| `divisors(n)` | 約数を昇順で返す | 分解 + 約数の個数 |

```python
is_prime(10**18 + 9)        # -> True
is_prime(1)                 # -> False
factorize(360)              # -> [2, 2, 2, 3, 3, 5]
factorize_pairs(360)        # -> [(2, 3), (3, 2), (5, 1)]
factorize(10**18 + 1)       # -> [101, 9901, 999999000001]
divisors(12)                # -> [1, 2, 3, 4, 6, 12]
```

**注意**
- `factorize` の返り値は `prime.py` の `factorize`（`[(p, e), ...]`）と形が違う。同じ形が欲しいときは `factorize_pairs`。
- 目安: 10^18 級の数 200 個の分解で 0.1 秒。
- n が 10^12 以下で個数が少なければ `prime.py` の試し割りで足りる。

<a id="fps"></a>
## fps.py — 形式的冪級数（FPS）

mod 998244353 の多項式・冪級数の演算。多項式は係数のリスト（`f[i]` が x^i の係数）。関数はすべて新しいリストを返す。`deg` を省略すると `len(f)` 項まで求める。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `convolution(a, b)` | 積 | O(N log N) |
| `fps_add(f, g)` / `fps_sub(f, g)` | 和 / 差 | O(N) |
| `fps_mul(f, g, deg)` | f·g mod x^deg | O(N log N) |
| `fps_inv(f, deg)` | 1/f（`f[0] != 0`） | O(N log N) |
| `fps_div(f, g, deg)` | f/g（冪級数として。`g[0] != 0`） | O(N log N) |
| `fps_diff(f)` / `fps_integral(f)` | 微分 / 積分（定数項 0） | O(N) |
| `fps_log(f, deg)` | log f（`f[0] == 1`） | O(N log N) |
| `fps_exp(f, deg)` | exp f（`f[0] == 0`） | O(N log N) |
| `fps_pow(f, k, deg)` | f^k（k >= 0、`f[0]` は何でもよい。0^0 = 1） | O(N log N) |
| `fps_sqrt(f, deg)` | √f のひとつ。存在しなければ `None` | O(N log N) |
| `poly_divmod(f, g)` | 多項式としての商と余り `(q, r)` | O(N log N) |
| `fps_eval(f, x)` | f(x) | O(N) |
| `taylor_shift(f, c)` | f(x + c) の係数 | O(N log N) |

```python
fps_inv([1, 1], 4)                 # -> [1, 998244352, 1, 998244352]   （1/(1+x) = 1 - x + x^2 - x^3）
fps_div([1], [1, 998244352], 4)    # -> [1, 1, 1, 1]                   （1/(1-x)）
fps_exp([0, 1], 4)                 # -> [1, 1, 499122177, 166374059]   （1, 1, 1/2, 1/6）
fps_log([1, 1], 4)                 # -> [0, 1, 499122176, 332748118]   （0, 1, -1/2, 1/3）
fps_pow([1, 1], 3, 4)              # -> [1, 3, 3, 1]
fps_sqrt([1, 2, 1])                # -> [1, 1, 0]
poly_divmod([5, 0, 1], [1, 1])     # -> ([998244352, 1], [6])          （x^2+5 = (x-1)(x+1) + 6）
taylor_shift([0, 0, 1], 1)         # -> [1, 2, 1]                      （(x+1)^2）
fps_eval([1, 2, 3], 2)             # -> 17
fps_mul([1, 1], [1, 1])            # -> [1, 2]                         （deg 省略時は len(f) 項で切る）
```

**注意**
- **係数は 0 以上 MOD 未満に正規化して渡すこと**（負の数は `% MOD` してから）。範囲外の値を渡すと誤った結果になり得る。
- `fps_mul` の `deg` を省略すると `len(f)` 項に切り詰められる。全部の項が欲しいときは `convolution` を使う。
- `fps_sqrt` は2つある平方根のどちらを返すか決まっていない（`fps_sqrt([4, 4, 1])` は `-(2 + x)` を返す）。
- `poly_divmod` は高次の 0 係数を取り除いて返す（余りが 0 なら `[]`）。
- 目安（N = 5×10^5）: inv 0.5 秒、log 0.7 秒、sqrt 0.7 秒、exp 1.6 秒、pow 1.6 秒。

<a id="int_util"></a>
## int_util.py — 整数の小道具

浮動小数点の誤差で WA しないための、整数だけで計算する関数群。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `floor_div(a, b)` / `ceil_div(a, b)` | 床 / 天井の割り算（b は負でもよい） | O(1) |
| `isqrt(n)` / `is_square(n)` | floor(√n) / 平方数か | O(1) 相当 |
| `iroot(n, k)` / `iroot_ceil(n, k)` | floor / ceil の k 乗根（n >= 0, k >= 1） | O(log n) 回の累乗 |
| `ilog(n, b)` | b^e <= n となる最大の e（n >= 1, b >= 2） | O(log n) |
| `bisect_int(ok, ng, pred)` | めぐる式二分探索。境界の ok 側を返す | O(log) 回の pred |
| `ternary_search_int(f, lo, hi, minimize=True)` | 整数区間 [lo, hi] の単峰関数の (最小点, 最小値) | O(log) 回の f |
| `golden_section_search(f, lo, hi, minimize=True, iters=100)` | 実数区間の単峰関数の (最小点, 最小値) | iters 回の f |
| `stern_brocot_search(pred, limit)` | 有理数の二分探索 | O(log^2 limit) 回の pred |

```python
floor_div(-7, 2)                                       # -> -4
ceil_div(-7, 2)                                        # -> -3
isqrt(10**18 - 1)                                      # -> 999999999
iroot(10**18 - 1, 3)                                   # -> 999999
iroot_ceil(10, 2)                                      # -> 4
ilog(999, 10)                                          # -> 2
bisect_int(0, 10**9, lambda x: x * x <= 50)            # -> 7   （条件を満たす最大）
bisect_int(10**9, 0, lambda x: x * x >= 50)            # -> 8   （条件を満たす最小）
ternary_search_int(lambda x: (x - 3) ** 2, -100, 100)  # -> (3, 0)
stern_brocot_search(lambda p, q: p * p <= 2 * q * q, 10)   # -> ((7, 5), (10, 7))   （7/5 <= √2 < 10/7）
```

**注意**
- `bisect_int` は `pred(ok)` が True、`pred(ng)` が False であることが前提（ok と ng の大小はどちらでもよい）。
- `ternary_search_int` は「狭義に減って狭義に増える」関数用。最小値の台地は許すが、途中に平坦な区間があると正しく動かない。
- `stern_brocot_search` の `pred(p, q)` は「小さい側で True、大きい側で False」の単調性と `pred(0, 1) == True` が前提。分子・分母が limit 以下の範囲に False が無ければ、後者は `(1, 0)`（無限大）。
- `minimize=False` で最大化。

<a id="lagrange_interpolation"></a>
## lagrange_interpolation.py — ラグランジュ補間

n 個の点を通る n-1 次以下の多項式の値や係数を求める。「答えが N の k 次多項式になる」問題で、小さい N で k+1 個求めて大きい N の値を得るのに使う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `lagrange_eval_arith(y, t, mod, a=0, d=1)` | 評価点が等差 `x_i = a + i*d` のときの f(t) | O(N) |
| `lagrange_eval(xs, ys, t, mod)` | 一般の評価点での f(t) | O(N^2) |
| `lagrange_polynomial(xs, ys, mod)` | f の係数列（長さ n、低次から） | O(N^2) |

```python
y = [0, 1, 5, 14]                               # Σ_{i=1..N} i^2 の N = 0, 1, 2, 3（3次多項式）
lagrange_eval_arith(y, 10)                      # -> 385
lagrange_eval_arith(y, 10**18)                  # -> 254544589
lagrange_eval_arith([1, 9, 25], 4, 998244353, 1, 2)   # -> 16   （x = 1, 3, 5 で x^2 → x = 4）
lagrange_eval([1, 2, 4], [1, 4, 16], 3)         # -> 9
lagrange_polynomial([1, 2, 4], [1, 4, 16])      # -> [0, 0, 1]
```

**注意**
- mod は素数であること。
- `lagrange_eval_arith` は n <= mod かつ d が mod の倍数でないこと。
- `lagrange_eval` / `lagrange_polynomial` の `xs` は mod で相異なること。
- k 次多項式には k+1 個の点が必要。足りないと別の多項式になる（エラーにはならない）。
- N が 10^5 を超える補間で係数が欲しいときは `poly_extra.py` の `interpolate`（O(N log^2 N)）。

<a id="matrix"></a>
## matrix.py — 行列（mod p）

行列は list の list。DP の遷移を `dp_next = A × dp` と書いて `mat_pow` で高速化するのが主な用途。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `mat_mul(A, B, mod)` | 行列積 | O(N^3) |
| `mat_pow(A, k, mod)` | 行列累乗 | O(N^3 log k) |
| `mat_vec(A, v, mod)` | 行列 × 縦ベクトル | O(N^2) |
| `mat_identity(n)` | 単位行列 | O(N^2) |
| `mat_det(A, mod)` | 行列式 | O(N^3) |
| `mat_rank(A, mod)` | 階数 | O(N^2 M) |
| `mat_inv(A, mod)` | 逆行列。存在しなければ `None` | O(N^3) |
| `linear_equation(A, b, mod)` | 連立一次方程式 Ax = b | O(NM min(N, M)) |

```python
A = [[1, 1], [1, 0]]
mat_mul(A, A)                                   # -> [[2, 1], [1, 1]]
mat_pow(A, 10)                                  # -> [[89, 55], [55, 34]]
mat_pow(A, 10**18, 10**9 + 7)[0][1]             # -> 209783453   （フィボナッチ数 F(10^18)）
mat_vec(A, [1, 0])                              # -> [1, 1]
mat_det([[1, 2], [3, 4]])                       # -> 998244351   （-2）
mat_rank([[1, 2], [2, 4]])                      # -> 1
mat_inv(A)                                      # -> [[0, 1], [1, 998244352]]
mat_inv([[1, 2], [2, 4]])                       # -> None
linear_equation([[1, 2], [3, 4]], [5, 6], 7)    # -> ([3, 1], [])
linear_equation([[1, 1]], [3])                  # -> ([3, 0], [[998244352, 1]])
linear_equation([[1, 1], [1, 1]], [1, 2])       # -> None
```

**注意**
- `mat_det` / `mat_rank` / `mat_inv` / `linear_equation` は mod が素数であること。`mat_mul` / `mat_pow` / `mat_vec` は任意の mod でよい。
- `linear_equation` の返り値は、解なしで `None`、解ありで `(解の1つ, 核の基底)`。一般解は「解の1つ + 基底の線形結合」で、解の個数は mod^(基底の本数)。
- 目安: 200×200 の `mat_mul` 1回で 0.05 秒。
- 線形漸化式の第 N 項だけなら `bostan_mori.py` の方が速い。

<a id="mod_arith"></a>
## mod_arith.py — 離散対数・平方根・原始根

| 関数 | 内容 | 計算量 |
|---|---|---|
| `discrete_log(x, y, m)` | x^k ≡ y (mod m) となる最小の k >= 0。無ければ -1 | O(√m) |
| `mod_sqrt(a, p)` | r^2 ≡ a (mod p) となる r。無ければ -1 | O(log^2 p) |
| `primitive_root(p)` | 素数 p の最小の原始根 | O(√p) |
| `mod_order(a, m)` | a^k ≡ 1 (mod m) となる最小の k >= 1。無ければ -1 | O(√m) |

```python
discrete_log(2, 8, 13)        # -> 3
discrete_log(2, 3, 7)         # -> -1
discrete_log(2, 8, 12)        # -> 3      （m は合成数でもよい）
mod_sqrt(2, 7)                # -> 4      （4^2 = 16 ≡ 2。もう一方の解は 7 - 4 = 3）
mod_sqrt(3, 7)                # -> -1
primitive_root(998244353)     # -> 3
mod_order(2, 7)               # -> 3
mod_order(2, 4)               # -> -1     （gcd(a, m) != 1）
```

**注意**
- `discrete_log` は 0^0 = 1 として扱う（`discrete_log(0, 1, 5)` は 0）。
- `mod_sqrt` と `primitive_root` は p が素数であること。
- `primitive_root` と `mod_order` は内部で試し割りをするので、p（m）は 10^12 程度まで。

<a id="monotone_minima"></a>
## monotone_minima.py — Monotone Minima と DP 高速化

「最適な遷移元が単調に動く」DP を O(N^2) から O(N log N) に落とす。すべて非再帰。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `monotone_minima(h, w, f)` | 各行の最小値の列が単調非減少な行列で、各行の (最小の列, 最小値) | f を O((H+W) log H) 回 |
| `divide_and_conquer_dp(dp, cost)` | `new[j] = min_{i<j} dp[i] + cost(i, j)` の1段分 | cost を O(N log N) 回 |
| `min_plus_convolution_convex(a, b)` | `c[k] = min_{i+j=k} a[i] + b[j]`（b が下に凸） | O((N+M) log(N+M)) |

```python
A = [[3, 1, 4], [2, 1, 0], [5, 6, 2]]
monotone_minima(3, 3, lambda i, j: A[i][j])       # -> ([1, 2, 2], [1, 0, 2])

# [1, 3, 2, 7, 4] を 2 個の区間に分け、(区間和)^2 の合計を最小化
INF = float("inf")
pre = [0, 1, 4, 6, 13, 17]                        # 累積和
cost = lambda i, j: (pre[j] - pre[i]) ** 2        # 区間 [i, j) のコスト
dp = [0] + [INF] * 5
dp = divide_and_conquer_dp(dp, cost)              # -> [INF, 1, 16, 36, 169, 289]   （1 区間）
dp = divide_and_conquer_dp(dp, cost)              # -> [INF, INF, 10, 20, 85, 157]  （2 区間）

min_plus_convolution_convex([5, 1, 4], [0, 1, 3, 6])   # -> [5, 1, 2, 4, 7, 10]
```

**注意**
- 単調性（Monge 性）は検査しない。満たさない入力でもエラーにならず誤答になる。
- `divide_and_conquer_dp` の INF は `float("inf")`。`dp[i]` が INF の i は遷移元にしない。`new[0]` は常に INF。
- `min_plus_convolution_convex` は b 側が凸であること（a は任意）。max-plus で上に凸の場合は符号を反転して使う。
- 同じ値のときは最も左の列を返す。

<a id="number_theory"></a>
## number_theory.py — 整数論の小物

| 関数 | 内容 | 計算量 |
|---|---|---|
| `ext_gcd(a, b)` | `a*x + b*y = g = gcd(a, b)` となる `(g, x, y)` | O(log) |
| `mod_inv(a, m)` | a の mod m での逆元（m は素数でなくてよい） | O(log) |
| `crt(rs, ms)` | 中国剰余定理。`x ≡ rs[i] (mod ms[i])` を満たす `(x, lcm)` | O(K log) |
| `floor_sum(n, m, a, b)` | `Σ_{i=0}^{n-1} floor((a*i + b) / m)` | O(log) |
| `quotient_ranges(n)` | floor(n / i) が等しい i の区間 `(l, r, q)` を列挙 | O(√N) |
| `ceil_div(a, b)` | 切り上げ除算（負の数でも正しい） | O(1) |

```python
ext_gcd(30, 18)             # -> (6, -1, 2)       （30*(-1) + 18*2 = 6）
mod_inv(3, 10)              # -> 7
crt([2, 3, 2], [3, 5, 7])   # -> (23, 105)
crt([1, 3], [4, 6])         # -> (9, 12)          （法が互いに素でなくてもよい）
crt([0, 1], [2, 4])         # -> (0, 0)           （解なし）
floor_sum(4, 10, 6, 3)      # -> 3
quotient_ranges(10)         # -> [(1, 2, 10), (2, 3, 5), (3, 4, 3), (4, 6, 2), (6, 11, 1)]
ceil_div(-7, 2)             # -> -3
```

**注意**
- `crt` は解なしで `(0, 0)` を返す（ACL と同じ）。解ありなら 0 <= x < lcm。
- `mod_inv` は gcd(a, m) != 1 のとき ValueError。
- `quotient_ranges` の区間は半開区間 `[l, r)`。i は 1 以上 n 以下のみで、q = 0 の区間は含まない。
- `floor_sum` は n >= 0、m >= 1。a, b は負でもよい。

<a id="poly_extra"></a>
## poly_extra.py — 多項式の追加機能

mod 998244353（NTT 内蔵）。多項式は係数のリスト（`0 <= f[i] < MOD`）。分割統治で「たくさんの多項式の積」「たくさんの点での値」を求める。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `product_all(polys)` | 多項式たちの総積（空なら `[1]`） | O(N log^2 N) |
| `multipoint_evaluation(f, xs)` | `[f(x) for x in xs]` | O((N+M) log^2) |
| `interpolate(xs, ys)` | `f(xs[i]) = ys[i]` となる次数 N 未満の多項式 | O(N log^2 N) |
| `sum_of_rationals(nums, dens)` | `Σ nums[i]/dens[i]` を通分した `(分子, 分母)` | O(N log^2 N) |
| `sum_of_geometric(a, b, deg)` | `[Σ_i a[i]*b[i]^k for k in range(deg)]` | O((N+deg) log^2) |
| `power_sums(b, deg)` | `[Σ_i b[i]^k for k in range(deg)]` | O((N+deg) log^2) |

```python
product_all([[1, 1], [1, 2], [1, 3]])           # -> [1, 6, 11, 6]   （(1+x)(1+2x)(1+3x)）
multipoint_evaluation([1, 2, 3], [0, 1, 2])     # -> [1, 6, 17]
interpolate([0, 1, 2], [1, 6, 17])              # -> [1, 2, 3]
sum_of_rationals([[1], [1]], [[1, 1], [1, 2]])  # -> ([2, 3], [1, 3, 2])   （1/(1+x) + 1/(1+2x)）
sum_of_geometric([1, 2], [3, 4], 4)             # -> [3, 11, 41, 155]
power_sums([1, 2, 3], 4)                        # -> [3, 6, 14, 36]
```

**注意**
- `interpolate` の `xs` は相異なること。
- `product_all([[1, a_i], ...])` の x^k の係数は「k 個選んだ積の総和」（基本対称式）になる。
- ファイル内の `convolution` や `fps_*` は内部用のコピー。直接呼ぶなら係数を正規化して渡す。
- 目安: 1次式 2×10^5 個の総積 0.5〜0.9 秒、多点評価 2^16 で 0.4〜0.5 秒、補間 2^16 で 0.5〜0.9 秒、`power_sums` 2×10^5 で 0.7〜1.1 秒、`sum_of_rationals` 2×10^5 で 1.1〜1.5 秒。

<a id="prime"></a>
## prime.py — 素数（篩・素因数分解・約数）

| 関数 | 内容 | 計算量 |
|---|---|---|
| `primes_upto(n)` | n 以下の素数のリスト | O(N log log N) |
| `is_prime_table(n)` | 素数判定テーブル（bytearray、0/1） | O(N log log N) |
| `spf_table(n)` | 最小素因数テーブル | O(N log log N) |
| `factorize_spf(x, spf)` | SPF を使った素因数分解 `[(p, e), ...]` | O(log x) |
| `divisors_spf(x, spf)` | SPF を使った約数列挙（順不同） | 約数の個数 |
| `is_prime(n)` | 試し割りの素数判定 | O(√N) |
| `factorize(n)` | 試し割りの素因数分解 `[(p, e), ...]` | O(√N) |
| `divisors(n)` | 約数列挙（昇順） | O(√N) |
| `divisors_from_factors(pf)` | `[(p, e), ...]` から約数列挙（順不同） | 約数の個数 |
| `euler_phi(n)` / `euler_phi_table(n)` | オイラーの φ 関数 / そのテーブル | O(√N) / O(N log log N) |
| `mobius_table(n)` | メビウス関数のテーブル | O(N log log N) |
| `segment_sieve(l, r)` | `[l, r)` の素数のリスト | O(√r + (r-l) log log r) |

```python
primes_upto(30)                         # -> [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
spf = spf_table(100)
spf[91]                                 # -> 7
factorize_spf(60, spf)                  # -> [(2, 2), (3, 1), (5, 1)]
sorted(divisors_spf(12, spf))           # -> [1, 2, 3, 4, 6, 12]
is_prime(10**9 + 7)                     # -> True
factorize(360)                          # -> [(2, 3), (3, 2), (5, 1)]
divisors(12)                            # -> [1, 2, 3, 4, 6, 12]
euler_phi(12)                           # -> 4
euler_phi_table(6)                      # -> [0, 1, 1, 2, 2, 4, 2]
mobius_table(6)                         # -> [0, 1, -1, -1, 0, -1, 1]
segment_sieve(10**12, 10**12 + 100)     # -> [1000000000039, 1000000000061, 1000000000063, 1000000000091]
```

**注意**
- 多数の数（10^6 以下）を分解するなら `spf_table` + `factorize_spf`、1個だけなら `factorize`。
- `divisors_spf` と `divisors_from_factors` は順不同。昇順が必要なら `sorted` する。
- `factorize(1)` は `[]`。
- n が 10^12 を超える素因数分解・素数判定は `fast_factorize.py`。
- `segment_sieve` は r <= 10^12 程度、r - l <= 10^6〜10^7 程度まで。
- 目安: `primes_upto(10**7)` で 0.15 秒。

<a id="prime_count"></a>
## prime_count.py — 素数の個数・乗法的関数の和

N 以下の素数の個数 π(N) と素数の総和（Lucy DP）、乗法的関数の和（min_25 篩の後半）。篩が届かない N = 10^10〜10^11 用。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `prime_count(n)` | n 以下の素数の個数 | O(N^(3/4)) |
| `prime_sum(n, mod=None)` | n 以下の素数の総和 | O(N^(3/4)) |
| `prime_count_table(n)` | `(sq, small, large)`。`small[v] = π(v)`、`large[i] = π(n // i)` | O(N^(3/4)) |
| `prime_sum_table(n, mod=None)` | 同じ形で素数の和 | O(N^(3/4)) |
| `multiplicative_sum(n, f, prime_small, prime_large, mod=None)` | 乗法的関数 F の和 `Σ_{i=1..n} F(i)` | N = 10^10 程度まで |

```python
prime_count(100)                 # -> 25
prime_count(10**9)               # -> 50847534
prime_sum(100)                   # -> 1060

# オイラーの φ 関数の和（φ(p) = p - 1、φ(p^e) = p^e - p^(e-1)）
n = 10**6
sq, cs, cl = prime_count_table(n)        # sq = floor(√n) = 1000
_, ss, sl = prime_sum_table(n)
ps = [ss[i] - cs[i] for i in range(sq + 1)]              # Σ_{p <= v} (p - 1)
pl = [0] + [sl[i] - cl[i] for i in range(1, sq + 1)]     # Σ_{p <= n // i} (p - 1)
multiplicative_sum(n, lambda p, e: p ** e - p ** (e - 1), ps, pl)   # -> 303963552392
```

**注意**
- テーブルの添字: `small` は 0 <= v <= sq、`large` は 1 <= i <= sq（`large[0]` は使わない）。
- `multiplicative_sum` に渡す「素数での F の和」は自分で組み立てる。F(p) が p の1次式までなら上の例のように個数と和のテーブルから作れる。2次以上の多項式には素数の2乗和などのテーブルが別途必要で、このファイルには無い。
- `f(p, e)` は F(p^e) を返す関数（e >= 1）。
- 目安: `prime_count` は 10^10 で 0.13 秒、10^11 で 0.5 秒。φ の和は 10^10 で 0.6 秒。

<a id="set_power_series"></a>
## set_power_series.py — 集合冪級数

長さ 2^n のリスト（`f[S]` が集合 S の係数）を、積を subset convolution として扱う。「集合をいくつかのブロックに分割する」数え上げ（連結グラフの数など）で使う。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `subset_convolution(a, b, mod)` | `(a*b)[S] = Σ_{T⊆S} a[T]*b[S\T]` | O(n^2 2^n) |
| `sps_inv(f, mod)` | f·g = 1 となる g（`f[0]` が可逆） | O(n^2 2^n) |
| `sps_exp(f, mod)` | exp(f)（`f[0] == 0`）。S を非空ブロックに分割し各ブロックの f を掛けた総和 | O(n^2 2^n) |
| `sps_log(f, mod)` | exp の逆（`f[0] == 1`） | O(n^2 2^n) |
| `sps_compose_egf(c, g, mod)` | `Σ_k c[k]*g^k/k!`（`g[0] == 0`）。k 個のブロックに分けたとき重み c[k] | O(n^2 2^n) |
| `sps_compose_poly(p, g, mod)` | 多項式 p に g を代入した p(g) | O(n^2 2^n + n·deg p) |

```python
f = [0, 1, 1, 1]
sps_exp(f)                                        # -> [1, 1, 1, 2]   （{0,1} の分割は 2 通り）
sps_log([1, 1, 1, 2])                             # -> [0, 1, 1, 1]
sps_compose_egf([0, 0, 1], f)                     # -> [0, 0, 0, 1]   （ちょうど 2 ブロックに分ける）
subset_convolution([1, 2, 3, 4], [5, 6, 7, 8])    # -> [5, 16, 22, 60]
sps_inv([1, 2, 3, 4])                             # -> [1, 998244351, 998244350, 8]

# 3 頂点の連結グラフの数: G[S] = S 上のグラフの数 = 2^(S 内の辺の数)
G = [1, 1, 1, 2, 1, 2, 2, 8]
sps_log(G)                                        # -> [0, 1, 1, 1, 1, 1, 1, 4]
```

**注意**
- mod は素数でなくてよい（割り算をしない）。`sps_inv` だけ `f[0]` の逆元を使う。
- `sps_compose_egf` の `c` は長さ n+1 以上であること。
- 目安: n = 20 で `subset_convolution`・`sps_exp` が各 2.7 秒。制限 2 秒の問題で n = 20 は通らない可能性がある。`sps_log` は `sps_exp` より重い。
- mod なしの subset convolution は `bitwise_convolution.py` にある。

<a id="xor_basis"></a>
## xor_basis.py — XOR 基底

整数の集合から「いくつか選んで xor して作れる値」の全体を管理する。各操作 O(log A)（A は値の上限）。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `XorBasis(a=())` | 空、または iterable から構築 | O(N log A) |
| `.add(x)` | x を追加。基底が増えたら（既存の値から作れなかったら）True | O(log A) |
| `.contains(x)` | x を作れるか（0 は常に作れる） | O(log A) |
| `.rank` | 基底の本数（プロパティ）。作れる値は 2^rank 種類 | O(1) |
| `.max_xor(x=0)` / `.min_xor(x=0)` | x ^ (作れる値) の最大 / 最小 | O(log A) |
| `.kth(k)` | 作れる値のうち小さい方から k 番目（0-indexed） | O(log A) |
| `.basis` | 基底のリスト | — |
| `.merge(other)` | 別の基底を併合 | O(log^2 A) |

```python
xb = XorBasis([3, 5])
xb.add(6)                          # -> False   （6 = 3 ^ 5 で作れる）
xb.add(8)                          # -> True
xb.rank                            # -> 3
xb.contains(14)                    # -> True    （14 = 6 ^ 8）
xb.contains(1)                     # -> False
xb.max_xor()                       # -> 14
xb.max_xor(1)                      # -> 15
xb.min_xor(7)                      # -> 1
[xb.kth(k) for k in range(8)]      # -> [0, 3, 5, 6, 8, 11, 13, 14]
```

**注意**
- `rank` はメソッドではなくプロパティ（`xb.rank()` ではなく `xb.rank`）。
- `kth(k)` は 0 <= k < 2^rank。0 番目は常に 0。
- N 個の数から作れる値 v について、v を作る選び方は 2^(N - rank) 通り。
- 値は非負整数であること。

<a id="zeta_mobius"></a>
## zeta_mobius.py — 高速ゼータ・メビウス変換

「部分集合についての和」「約数についての和」を一括で求める変換と、その逆変換。すべて配列をその場で書き換える（戻り値も同じ配列）。mod を省略すると mod を取らない。

| 関数 | 内容 | 計算量 |
|---|---|---|
| `subset_zeta(f, mod)` / `subset_mobius(g, mod)` | `g[S] = Σ_{T⊆S} f[T]` とその逆 | O(n 2^n) |
| `superset_zeta(f, mod)` / `superset_mobius(g, mod)` | `g[S] = Σ_{T⊇S} f[T]` とその逆 | O(n 2^n) |
| `divisor_zeta(f, mod)` / `divisor_mobius(g, mod)` | `g[n] = Σ_{d\|n} f[d]` とその逆 | O(N log log N) |
| `multiple_zeta(f, mod)` / `multiple_mobius(g, mod)` | `g[n] = Σ_{n\|m, m<=N} f[m]` とその逆 | O(N log log N) |
| `gcd_convolution(a, b, mod)` | `c[k] = Σ_{gcd(i,j)=k} a[i]*b[j]` | O(N log log N) |
| `lcm_convolution(a, b, mod)` | `c[k] = Σ_{lcm(i,j)=k} a[i]*b[j]`（k <= N のみ） | O(N log log N) |

```python
subset_zeta([1, 2, 3, 4])            # -> [1, 3, 4, 10]
superset_zeta([1, 2, 3, 4])          # -> [10, 6, 7, 4]
subset_mobius([1, 3, 4, 10])         # -> [1, 2, 3, 4]

f = [0, 1, 1, 1, 1, 1, 1]            # 添字 1..6 を使う（f[0] は使わない）
divisor_zeta(f[:])                   # -> [0, 1, 2, 2, 3, 2, 4]   （約数の個数）
multiple_zeta(f[:])                  # -> [0, 6, 3, 2, 1, 1, 1]   （6 以下の倍数の個数）
gcd_convolution(f, f)                # -> [0, 23, 7, 3, 1, 1, 1]  （gcd(i, j) = k となる組の数）
lcm_convolution(f, f)                # -> [0, 1, 3, 3, 5, 3, 9]
```

**注意**
- ゼータ・メビウス変換は引数を書き換える。元の配列を残したいときは `f[:]` を渡す。
- 部分集合版は配列長 2^n。約数・倍数版は配列長 N+1 で、添字 0 は触らない。
- `gcd_convolution` / `lcm_convolution` の a, b は同じ長さ（N+1）。`lcm_convolution` は lcm が N を超える組を捨てる。
- 和の代わりに max / min を集めたいときは、ソースの内側の `+=` を書き換えて使う。
- and / or / xor の畳み込みは `bitwise_convolution.py`。
