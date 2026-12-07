"""
Lyndon 分解（Duval のアルゴリズム）と最小巡回シフト
s は文字列でも、比較可能な値のリストでもよい。

lyndon_factorization(s) : s を Lyndon 語の広義単調減少列 w1 >= w2 >= ... に分解する。
                          各語の開始位置のリスト（最後に len(s) を付けたもの）を返す   O(N)
                          例: "abcab" -> [0, 3, 5]  （"abc" + "ab"）
                          - Lyndon 語: 自分の真の接尾辞のどれよりも辞書順で真に小さい文字列
                          - 最後の語の開始位置 = 辞書順最小の接尾辞の開始位置
min_rotation(s)         : s の巡回シフト s[i:] + s[:i] が辞書順最小となる i（複数あれば最小の i） O(N)
max_rotation(s)         : 同じく辞書順最大となる i（複数あれば最小の i）
canonical_rotation(s)   : 辞書順最小の巡回シフトそのもの（数珠の同一視に使う）

使用例:
"""


def lyndon_factorization(s):
    n = len(s)
    res = [0]
    i = 0
    while i < n:
        # s[i:] の先頭から、Lyndon 語 w の繰り返し w^k + (w の接頭辞) を最長に伸ばす
        j = i + 1
        k = i
        while j < n and s[k] <= s[j]:
            if s[k] < s[j]:
                k = i
            else:
                k += 1
            j += 1
        w = j - k
        while i <= k:
            i += w
            res.append(i)
    return res


def _rotation(s, less):
    n = len(s)
    if n == 0:
        return 0
    i = 0
    j = 1
    k = 0
    while i < n and j < n and k < n:
        a = s[(i + k) % n]
        b = s[(j + k) % n]
        if a == b:
            k += 1
            continue
        if less(b, a):
            # j 側の方が良い → i..i+k は答えにならない
            i += k + 1
        else:
            j += k + 1
        if i == j:
            j += 1
        k = 0
    return min(i, j)


def min_rotation(s):
    return _rotation(s, lambda x, y: x < y)


def max_rotation(s):
    return _rotation(s, lambda x, y: x > y)


def canonical_rotation(s):
    i = min_rotation(s)
    return s[i:] + s[:i]
