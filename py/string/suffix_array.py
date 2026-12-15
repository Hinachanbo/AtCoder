"""
Suffix Array（SA-IS）と LCP 配列
s は文字列でも、比較可能な値のリストでもよい（内部で座標圧縮する）

suffix_array(s)      : sa[i] = 辞書順で i 番目の接尾辞の開始位置   O(N)
lcp_array(s, sa)     : lcp[i] = s[sa[i]:] と s[sa[i+1]:] の最長共通接頭辞の長さ（長さ N-1）  O(N)
count_distinct_substrings(s) : 相異なる（空でない）部分文字列の個数  O(N)
sa_search(s, sa, p)  : s の中に p が現れる開始位置を sa 上の区間 [lo, hi) で返す  O(|p| log N)
                       出現回数は hi - lo、位置は sa[lo:hi]

SA-IS は再帰するが、1回ごとに長さが半分以下になるので深さは O(log N)（再帰上限の変更は不要）。

使用例:
ABC362-G Count Substring Query https://atcoder.jp/contests/abc362/submissions/81397801
"""


def _sa_is(s, upper):
    n = len(s)
    if n == 0:
        return []
    if n == 1:
        return [0]
    if n == 2:
        return [0, 1] if s[0] < s[1] else [1, 0]
    sa = [0] * n
    # ls[i]: s[i:] が S 型（s[i:] < s[i+1:]）か
    ls = [False] * n
    for i in range(n - 2, -1, -1):
        ls[i] = ls[i + 1] if s[i] == s[i + 1] else s[i] < s[i + 1]
    sum_l = [0] * (upper + 1)
    sum_s = [0] * (upper + 1)
    for i in range(n):
        if not ls[i]:
            sum_s[s[i]] += 1
        else:
            sum_l[s[i] + 1] += 1
    for i in range(upper + 1):
        sum_s[i] += sum_l[i]
        if i < upper:
            sum_l[i + 1] += sum_s[i]

    def induce(lms):
        for i in range(n):
            sa[i] = -1
        buf = sum_s[:]
        for d in lms:
            if d == n:
                continue
            c = s[d]
            sa[buf[c]] = d
            buf[c] += 1
        buf = sum_l[:]
        c = s[n - 1]
        sa[buf[c]] = n - 1
        buf[c] += 1
        for i in range(n):
            v = sa[i]
            if v >= 1 and not ls[v - 1]:
                c = s[v - 1]
                sa[buf[c]] = v - 1
                buf[c] += 1
        buf = sum_l[:]
        for i in range(n - 1, -1, -1):
            v = sa[i]
            if v >= 1 and ls[v - 1]:
                c = s[v - 1] + 1
                buf[c] -= 1
                sa[buf[c]] = v - 1

    lms_map = [-1] * (n + 1)
    lms = []
    m = 0
    for i in range(1, n):
        if not ls[i - 1] and ls[i]:
            lms_map[i] = m
            m += 1
            lms.append(i)
    induce(lms)
    if m:
        sorted_lms = [v for v in sa if lms_map[v] != -1]
        rec_s = [0] * m
        rec_upper = 0
        for i in range(1, m):
            l = sorted_lms[i - 1]
            r = sorted_lms[i]
            end_l = lms[lms_map[l] + 1] if lms_map[l] + 1 < m else n
            end_r = lms[lms_map[r] + 1] if lms_map[r] + 1 < m else n
            same = True
            if end_l - l != end_r - r:
                same = False
            else:
                while l < end_l:
                    if s[l] != s[r]:
                        break
                    l += 1
                    r += 1
                if l == n or s[l] != s[r]:
                    same = False
            if not same:
                rec_upper += 1
            rec_s[lms_map[sorted_lms[i]]] = rec_upper
        rec_sa = _sa_is(rec_s, rec_upper)
        for i in range(m):
            sorted_lms[i] = lms[rec_sa[i]]
        induce(sorted_lms)
    return sa


def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    vals = sorted(set(s))
    idx = {v: i for i, v in enumerate(vals)}
    return _sa_is([idx[c] for c in s], len(vals) - 1)


def lcp_array(s, sa):
    n = len(s)
    if n <= 1:
        return []
    rnk = [0] * n
    for i in range(n):
        rnk[sa[i]] = i
    lcp = [0] * (n - 1)
    h = 0
    for i in range(n):
        if h > 0:
            h -= 1
        r = rnk[i]
        if r == 0:
            continue
        j = sa[r - 1]
        while j + h < n and i + h < n and s[j + h] == s[i + h]:
            h += 1
        lcp[r - 1] = h
    return lcp


def count_distinct_substrings(s):
    n = len(s)
    sa = suffix_array(s)
    return n * (n + 1) // 2 - sum(lcp_array(s, sa))


def sa_search(s, sa, p):
    n = len(s)
    m = len(p)
    # s[sa[i]:sa[i]+m] >= p となる最小の i
    lo = -1
    hi = n
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if s[sa[mid]:sa[mid] + m] < p:
            lo = mid
        else:
            hi = mid
    left = hi
    # s[sa[i]:sa[i]+m] > p となる最小の i
    lo = -1
    hi = n
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if s[sa[mid]:sa[mid] + m] <= p:
            lo = mid
        else:
            hi = mid
    return left, hi
