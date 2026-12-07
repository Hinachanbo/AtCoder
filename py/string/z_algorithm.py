"""
Z algorithm / MP(KMP) / 文字列検索   すべて O(N)
s は文字列でもリストでもよい

z_algorithm(s)        : z[i] = s と s[i:] の最長共通接頭辞の長さ（z[0] = len(s)）
mp_table(s)           : b[i] = s[:i] の「接頭辞かつ接尾辞（自身を除く）」の最長の長さ（b[0] = -1、長さ N+1）
kmp_search(t, p)      : t の中で p が現れる開始位置のリスト（p が空なら [0..len(t)]）
z_search(t, p)        : 同上（Z algorithm 版。t, p は同じ型で + で連結できること）
min_period(s)         : s の最小周期の長さ（s[i] == s[i+p] が全 i で成り立つ最小の p）

使用例:
"""


def z_algorithm(s):
    n = len(s)
    if n == 0:
        return []
    z = [0] * n
    z[0] = n
    i = 1
    j = 0
    while i < n:
        while i + j < n and s[j] == s[i + j]:
            j += 1
        z[i] = j
        if j == 0:
            i += 1
            continue
        k = 1
        while k < j and k + z[k] < j:
            z[i + k] = z[k]
            k += 1
        i += k
        j -= k
    return z


def mp_table(s):
    n = len(s)
    b = [-1] * (n + 1)
    j = -1
    for i in range(n):
        while j >= 0 and s[i] != s[j]:
            j = b[j]
        j += 1
        b[i + 1] = j
    return b


def kmp_search(t, p):
    m = len(p)
    if m == 0:
        return list(range(len(t) + 1))
    b = mp_table(p)
    res = []
    j = 0
    for i in range(len(t)):
        while j >= 0 and (j == m or t[i] != p[j]):
            j = b[j]
        j += 1
        if j == m:
            res.append(i - m + 1)
    return res


def z_search(t, p):
    m = len(p)
    if m == 0:
        return list(range(len(t) + 1))
    z = z_algorithm(p + t)
    return [i for i in range(len(t) - m + 1) if z[i + m] >= m]


def min_period(s):
    n = len(s)
    if n == 0:
        return 0
    return n - mp_table(s)[n]
