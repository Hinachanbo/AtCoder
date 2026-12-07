import random
from math import comb, factorial
from fractions import Fraction
from _load import load

m = load("math/counting_sequences")
MOD = m.MOD
random.seed(1)

N = 60
# 愚直な表（mod なしの整数）
s1 = [[0] * (N + 1) for _ in range(N + 1)]
s2 = [[0] * (N + 1) for _ in range(N + 1)]
s1[0][0] = s2[0][0] = 1
for i in range(1, N + 1):
    for j in range(1, i + 1):
        s1[i][j] = s1[i - 1][j - 1] + (i - 1) * s1[i - 1][j]
        s2[i][j] = s2[i - 1][j - 1] + j * s2[i - 1][j]
for n in list(range(0, 40)) + [N]:
    assert m.stirling1_row(n) == [s1[n][k] % MOD for k in range(n + 1)], n
    assert m.stirling1_row(n, signed=True) == [(-1) ** (n - k) * s1[n][k] % MOD for k in range(n + 1)]
    assert m.stirling2_row(n) == [s2[n][k] % MOD for k in range(n + 1)], n
for mod in (7, 10 ** 9 + 7, 12, 1):
    t1 = m.stirling1_table(N, mod)
    t2 = m.stirling2_table(N, mod)
    for i in range(N + 1):
        assert t1[i] == [s1[i][j] % mod for j in range(i + 1)]
        assert t2[i] == [s2[i][j] % mod for j in range(i + 1)]
# 多項式として検証: x(x+1)...(x+n-1)
for n in (100, 257, 300):
    row = m.stirling1_row(n)
    x = random.randrange(MOD)
    v = 1
    for i in range(n):
        v = v * (x + i) % MOD
    w = 0
    for c in reversed(row):
        w = (w * x + c) % MOD
    assert v == w
    # Σ_k S(n,k) x(x-1)..(x-k+1) = x^n
    row2 = m.stirling2_row(n)
    x = random.randrange(1, 50)
    tot = 0
    ff = 1
    for k in range(n + 1):
        tot = (tot + row2[k] * ff) % MOD
        ff = ff * (x - k) % MOD
    assert tot == pow(x, n, MOD)

# ベル数
bell = [sum(s2[n]) for n in range(N + 1)]
assert m.bell_numbers(N) == [b % MOD for b in bell]
assert m.bell_numbers(0) == [1]
for mod in (5, 10 ** 9 + 7, 1 << 20):
    assert m.bell_numbers_mod(N, mod) == [b % mod for b in bell]
big = m.bell_numbers(300)
assert big == m.bell_numbers_mod(300, MOD)

# 分割数
M = 300
p = [0] * (M + 1)
p[0] = 1
for k in range(1, M + 1):
    for i in range(k, M + 1):
        p[i] += p[i - k]
assert m.partition_numbers(M) == [x % MOD for x in p]
assert m.partition_numbers(0) == [1]
for mod in (3, 10 ** 9 + 7):
    assert m.partition_numbers_mod(M, mod) == [x % mod for x in p]
# partition_table: i を j 個以下に分割
n0, m0 = 40, 45
tb = m.partition_table(n0, m0, 10 ** 9 + 7)
ref = [[0] * (m0 + 1) for _ in range(n0 + 1)]
ref[0] = [1] * (m0 + 1)
for j in range(1, m0 + 1):  # 各部分が j 以下
    for i in range(1, n0 + 1):
        ref[i][j] = ref[i][j - 1] + (ref[i - j][j] if i >= j else 0)
for i in range(n0 + 1):
    assert tb[i] == [x % (10 ** 9 + 7) for x in ref[i]]
    assert tb[i][m0] == p[i] and tb[i][i] == p[i]

# ベルヌーイ数
B = [Fraction(0)] * (N + 1)
B[0] = Fraction(1)
for n in range(1, N + 1):
    B[n] = -sum(comb(n + 1, k) * B[k] for k in range(n)) / (n + 1)
got = m.bernoulli_numbers(N)
for n in range(N + 1):
    assert got[n] == B[n].numerator * pow(B[n].denominator, MOD - 2, MOD) % MOD
assert B[1] == Fraction(-1, 2)
# 大きめサイズ: NTT 版（exp を使う）を任意 mod の漸化式版と照合
for big in (1, 2, 255, 256, 257, 1000, 3000):
    assert m.bell_numbers(big) == m.bell_numbers_mod(big, MOD)
    assert m.partition_numbers(big) == m.partition_numbers_mod(big, MOD)
print("ok")
