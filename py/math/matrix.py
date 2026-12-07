"""
行列（mod p）  行列は list の list

mat_mul(A, B, mod)          : 行列積                                   O(N^3)
mat_pow(A, k, mod)          : 行列累乗                                 O(N^3 log k)
mat_vec(A, v, mod)          : 行列 × 縦ベクトル                        O(N^2)
mat_identity(n)             : 単位行列
mat_det(A, mod)             : 行列式                                   O(N^3)
mat_rank(A, mod)            : 階数                                     O(N^2 M)
mat_inv(A, mod)             : 逆行列（存在しなければ None）            O(N^3)
linear_equation(A, b, mod)  : 連立一次方程式 Ax = b                    O(N M min(N, M))
                              解なしなら None、あれば (解の1つ, 解空間の基底のリスト)
                              一般解 = 解の1つ + 基底の線形結合。解の個数 = mod^(基底の本数)

mod は既定 998244353。mat_det / mat_rank / mat_inv / linear_equation は mod が素数であること。
mat_mul / mat_pow / mat_vec は mod が素数でなくてもよい。

DP の高速化では、遷移を「dp_next = A × dp」と書いて mat_pow する。

使用例:
"""
MOD = 998244353


def mat_identity(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def mat_mul(A, B, mod=MOD):
    m = len(B[0])
    res = []
    for Ai in A:
        row = [0] * m
        for k, a in enumerate(Ai):
            if a:
                Bk = B[k]
                for j in range(m):
                    row[j] = (row[j] + a * Bk[j]) % mod
        res.append(row)
    return res


def mat_vec(A, v, mod=MOD):
    res = []
    for Ai in A:
        s = 0
        for a, x in zip(Ai, v):
            s += a * x
        res.append(s % mod)
    return res


def mat_pow(A, k, mod=MOD):
    n = len(A)
    res = mat_identity(n)
    if mod == 1:
        return [[0] * n for _ in range(n)]
    A = [row[:] for row in A]
    while k:
        if k & 1:
            res = mat_mul(res, A, mod)
        k >>= 1
        if k:
            A = mat_mul(A, A, mod)
    return res


def mat_det(A, mod=MOD):
    n = len(A)
    a = [[x % mod for x in row] for row in A]
    det = 1
    for c in range(n):
        piv = -1
        for r in range(c, n):
            if a[r][c]:
                piv = r
                break
        if piv == -1:
            return 0
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            det = -det
        ac = a[c]
        det = det * ac[c] % mod
        inv = pow(ac[c], mod - 2, mod)
        for r in range(c + 1, n):
            ar = a[r]
            if ar[c]:
                f = ar[c] * inv % mod
                for j in range(c, n):
                    ar[j] = (ar[j] - f * ac[j]) % mod
    return det % mod


def mat_rank(A, mod=MOD):
    if not A:
        return 0
    n = len(A)
    m = len(A[0])
    a = [[x % mod for x in row] for row in A]
    rank = 0
    for c in range(m):
        piv = -1
        for r in range(rank, n):
            if a[r][c]:
                piv = r
                break
        if piv == -1:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        ac = a[rank]
        inv = pow(ac[c], mod - 2, mod)
        for r in range(rank + 1, n):
            ar = a[r]
            if ar[c]:
                f = ar[c] * inv % mod
                for j in range(c, m):
                    ar[j] = (ar[j] - f * ac[j]) % mod
        rank += 1
        if rank == n:
            break
    return rank


def mat_inv(A, mod=MOD):
    n = len(A)
    # [A | I] を掃き出して [I | A^{-1}] にする
    a = [[x % mod for x in row] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(A)]
    m = 2 * n
    for c in range(n):
        piv = -1
        for r in range(c, n):
            if a[r][c]:
                piv = r
                break
        if piv == -1:
            return None
        a[c], a[piv] = a[piv], a[c]
        ac = a[c]
        inv = pow(ac[c], mod - 2, mod)
        for j in range(c, m):
            ac[j] = ac[j] * inv % mod
        for r in range(n):
            if r != c:
                ar = a[r]
                f = ar[c]
                if f:
                    for j in range(c, m):
                        ar[j] = (ar[j] - f * ac[j]) % mod
    return [row[n:] for row in a]


def linear_equation(A, b, mod=MOD):
    """
    A: n 行 m 列、b: 長さ n。Ax = b を解く。
    解なし: None
    解あり: (x, basis)  x は解の1つ（長さ m）、basis は Av = 0 の解空間の基底（m - rank 本）
    """
    n = len(A)
    m = len(A[0]) if n else 0
    a = [[x % mod for x in row] + [b[i] % mod] for i, row in enumerate(A)]
    rank = 0
    piv_cols = []
    for c in range(m):
        if rank == n:
            break
        piv = -1
        for r in range(rank, n):
            if a[r][c]:
                piv = r
                break
        if piv == -1:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        ac = a[rank]
        inv = pow(ac[c], mod - 2, mod)
        for j in range(c, m + 1):
            ac[j] = ac[j] * inv % mod
        for r in range(n):
            if r != rank:
                ar = a[r]
                f = ar[c]
                if f:
                    for j in range(c, m + 1):
                        ar[j] = (ar[j] - f * ac[j]) % mod
        piv_cols.append(c)
        rank += 1
    for r in range(rank, n):
        if a[r][m]:
            return None
    x = [0] * m
    for i, c in enumerate(piv_cols):
        x[c] = a[i][m]
    is_piv = [False] * m
    for c in piv_cols:
        is_piv[c] = True
    basis = []
    for f in range(m):
        if is_piv[f]:
            continue
        v = [0] * m
        v[f] = 1
        for i, c in enumerate(piv_cols):
            v[c] = -a[i][f] % mod
        basis.append(v)
    return x, basis
