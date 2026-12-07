"""
Manacher（回文半径）  O(N)
s は文字列でもリストでもよい

manacher_odd(s)   : r[i] = s[i] を中心とする最長の奇数長回文の半径（回文は s[i-r+1 : i+r]、長さ 2r-1）
manacher(s)       : 長さ 2N-1 のリスト p。
                    p[2i]   = s[i] を中心とする最長回文の長さ（奇数）
                    p[2i+1] = s[i] と s[i+1] の間を中心とする最長回文の長さ（偶数、無ければ 0）
Palindrome(s).is_palindrome(l, r) : s[l:r] が回文か  O(1)

使用例:
"""


def manacher_odd(s):
    n = len(s)
    r = [0] * n
    i = 0
    j = 0
    while i < n:
        while i - j >= 0 and i + j < n and s[i - j] == s[i + j]:
            j += 1
        r[i] = j
        k = 1
        while i - k >= 0 and k + r[i - k] < j:
            r[i + k] = r[i - k]
            k += 1
        i += k
        j -= k
    return r


def manacher(s):
    n = len(s)
    if n == 0:
        return []
    # 文字の間に番兵 None を挟む: s0 # s1 # ... # s(n-1)
    t = [None] * (2 * n - 1)
    t[::2] = list(s)
    r = manacher_odd(t)
    res = [0] * (2 * n - 1)
    for i in range(2 * n - 1):
        x = r[i]
        if i % 2 == 0:
            # 中心が文字: 半径 x のうち文字は ceil(x/2) 個ぶん → 長さ 2*ceil(x/2)-1
            res[i] = ((x + 1) // 2) * 2 - 1
        else:
            res[i] = (x // 2) * 2
    return res


class Palindrome:
    def __init__(self, s):
        self.p = manacher(s)

    def is_palindrome(self, l, r):
        """s[l:r] が回文か（空・1文字は True）"""
        if r - l <= 1:
            return True
        return self.p[l + r - 1] >= r - l
