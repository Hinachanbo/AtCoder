"""
任意の2つの接尾辞の LCP・部分文字列の比較（Suffix Array + LCP 配列 + Sparse Table）
構築 O(N log N)、クエリ O(1)。SA-IS を内蔵している。
s は文字列でも、比較可能な値のリストでもよい。

q = LCPQuery(s)
q.sa / q.rank / q.lcp_arr      # 接尾辞配列・その逆・LCP 配列（lcp_arr[i] は sa[i] と sa[i+1] の LCP）
q.lcp(i, j)                    # s[i:] と s[j:] の最長共通接頭辞の長さ（i, j は 0..N。N は空文字列）
q.lcp_sub(l1, r1, l2, r2)      # s[l1:r1] と s[l2:r2] の最長共通接頭辞の長さ
q.compare(l1, r1, l2, r2)      # s[l1:r1] と s[l2:r2] の辞書順比較（-1: 前者が小さい / 0: 等しい / 1: 前者が大きい）
q.equal(l1, r1, l2, r2)        # 部分文字列が等しいか
q.count(l, r)                  # s[l:r] が s 中に現れる回数   O(log N)
q.range(l, r)                  # s[l:r] を接頭辞に持つ接尾辞の sa 上の区間 [lo, hi)   O(log N)

2つの文字列 a, b の間で比べたいときは a + [区切り] + b を渡す（区切りはどちらにも現れない値）。

SA-IS は再帰するが、深さは O(log N) なので再帰上限の変更は不要。

使用例:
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


class LCPQuery:
    def __init__(self, s):
        n = len(s)
        self.n = n
        sa = suffix_array(s)
        rnk = [0] * (n + 1)
        for i in range(n):
            rnk[sa[i]] = i
        self.sa = sa
        self.rank = rnk
        lcp = lcp_array(s, sa)
        self.lcp_arr = lcp
        # 最小値の Sparse Table
        table = [lcp]
        k = 1
        m = len(lcp)
        while 2 * k <= m:
            prev = table[-1]
            table.append([prev[i] if prev[i] < prev[i + k] else prev[i + k] for i in range(m - 2 * k + 1)])
            k *= 2
        self.table = table

    def lcp(self, i, j):
        n = self.n
        if i == j:
            return n - i
        if i == n or j == n:
            return 0
        a = self.rank[i]
        b = self.rank[j]
        if a > b:
            a, b = b, a
        k = (b - a).bit_length() - 1
        t = self.table[k]
        x = t[a]
        y = t[b - (1 << k)]
        return x if x < y else y

    def lcp_sub(self, l1, r1, l2, r2):
        v = self.lcp(l1, l2)
        if v > r1 - l1:
            v = r1 - l1
        if v > r2 - l2:
            v = r2 - l2
        return v

    def compare(self, l1, r1, l2, r2):
        len1 = r1 - l1
        len2 = r2 - l2
        v = self.lcp(l1, l2)
        if v >= len1 or v >= len2:
            return (len1 > len2) - (len1 < len2)
        # v 文字目で初めて異なる → 接尾辞の順位で決まる
        return -1 if self.rank[l1] < self.rank[l2] else 1

    def equal(self, l1, r1, l2, r2):
        return r1 - l1 == r2 - l2 and self.lcp(l1, l2) >= r1 - l1

    def range(self, l, r):
        """s[l:r] を接頭辞に持つ接尾辞たちの sa 上の区間 [lo, hi)"""
        n = self.n
        ln = r - l
        if ln == 0:
            return 0, n
        p = self.rank[l]
        table = self.table
        # 左へ: lcp_arr[lo..p-1] がすべて ln 以上である限り伸ばす
        lo = p
        for k in range(len(table) - 1, -1, -1):
            w = 1 << k
            if lo - w >= 0 and table[k][lo - w] >= ln:
                lo -= w
        hi = p
        m = n - 1
        for k in range(len(table) - 1, -1, -1):
            w = 1 << k
            if hi + w <= m and table[k][hi] >= ln:
                hi += w
        return lo, hi + 1

    def count(self, l, r):
        lo, hi = self.range(l, r)
        return hi - lo
