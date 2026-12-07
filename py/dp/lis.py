from bisect import bisect_left, bisect_right

"""
    LIS（最長増加部分列）  O(N log N)
    strict=True  : 狭義単調増加（a[i] < a[j]）
    strict=False : 広義単調増加（a[i] <= a[j]）

    lis_length(a, strict=True)   : LIS の長さ
    lis(a, strict=True)          : LIS を1つ復元し、その添字のリスト（昇順）を返す。値は [a[i] for i in 結果]
    lis_ends(a, strict=True)     : dp[i] = a[i] を末尾とする増加部分列の最長の長さ のリスト

    減少列がほしいときは a を反転するか、値を -1 倍する。

    使用例:
"""


def lis_length(a, strict=True):
    bis = bisect_left if strict else bisect_right
    # tail[k] = 長さ k+1 の増加部分列の末尾の最小値
    tail = []
    for x in a:
        k = bis(tail, x)
        if k == len(tail):
            tail.append(x)
        else:
            tail[k] = x
    return len(tail)


def lis_ends(a, strict=True):
    bis = bisect_left if strict else bisect_right
    tail = []
    res = []
    for x in a:
        k = bis(tail, x)
        if k == len(tail):
            tail.append(x)
        else:
            tail[k] = x
        res.append(k + 1)
    return res


def lis(a, strict=True):
    bis = bisect_left if strict else bisect_right
    n = len(a)
    tail = []
    tail_idx = []      # tail[k] を与えた添字
    prev = [-1] * n    # 復元用: 直前の要素の添字
    for i in range(n):
        x = a[i]
        k = bis(tail, x)
        if k == len(tail):
            tail.append(x)
            tail_idx.append(i)
        else:
            tail[k] = x
            tail_idx[k] = i
        if k:
            prev[i] = tail_idx[k - 1]
    res = []
    i = tail_idx[-1] if tail_idx else -1
    while i != -1:
        res.append(i)
        i = prev[i]
    res.reverse()
    return res
