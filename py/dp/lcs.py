"""
    LCS（最長共通部分列）  O(NM)
    s, t は文字列でもリストでもよい

    lcs_length(s, t)  : LCS の長さ（メモリ O(M)）
    lcs(s, t)         : LCS を1つ復元して返す（メモリ O(NM)）。
                        s が文字列なら文字列、そうでなければリストで返す
    lcs_pairs(s, t)   : LCS を1つ復元し、対応する添字の組 [(i, j), ...] を返す（s[i] == t[j]）

    使用例:
"""


def lcs_length(s, t):
    m = len(t)
    dp = [0] * (m + 1)
    for c in s:
        ndp = [0] * (m + 1)
        for j in range(m):
            if c == t[j]:
                ndp[j + 1] = dp[j] + 1
            else:
                a = dp[j + 1]
                b = ndp[j]
                ndp[j + 1] = a if a > b else b
        dp = ndp
    return dp[m]


def lcs_pairs(s, t):
    n = len(s)
    m = len(t)
    w = m + 1
    # dp[i * w + j] = s[:i] と t[:j] の LCS の長さ
    dp = [0] * ((n + 1) * w)
    for i in range(n):
        c = s[i]
        b0 = i * w
        b1 = b0 + w
        for j in range(m):
            if c == t[j]:
                dp[b1 + j + 1] = dp[b0 + j] + 1
            else:
                a = dp[b0 + j + 1]
                b = dp[b1 + j]
                dp[b1 + j + 1] = a if a > b else b
    res = []
    i = n
    j = m
    while i > 0 and j > 0:
        v = dp[i * w + j]
        if v == dp[(i - 1) * w + j]:
            i -= 1
        elif v == dp[i * w + j - 1]:
            j -= 1
        else:
            i -= 1
            j -= 1
            res.append((i, j))
    res.reverse()
    return res


def lcs(s, t):
    res = [s[i] for i, _ in lcs_pairs(s, t)]
    if isinstance(s, str):
        return "".join(res)
    return res
