"""
ランレングス圧縮  O(N)
s は文字列でもリストでもよい

rle(s)            : [(値, 連続個数), ...]      rle("aaabcc") -> [("a", 3), ("b", 1), ("c", 2)]
rle_decode(runs)  : rle の逆変換（リストで返す。文字列に戻すなら "".join(...)）
rle_ranges(s)     : [(値, l, r), ...]  各連続区間を半開区間 [l, r) で返す

使用例:
"""


def rle(s):
    res = []
    n = len(s)
    l = 0
    while l < n:
        r = l + 1
        c = s[l]
        while r < n and s[r] == c:
            r += 1
        res.append((c, r - l))
        l = r
    return res


def rle_decode(runs):
    res = []
    for c, k in runs:
        res.extend([c] * k)
    return res


def rle_ranges(s):
    res = []
    n = len(s)
    l = 0
    while l < n:
        r = l + 1
        c = s[l]
        while r < n and s[r] == c:
            r += 1
        res.append((c, l, r))
        l = r
    return res
