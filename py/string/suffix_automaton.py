class SuffixAutomaton:
    """
    Suffix Automaton（接尾辞オートマトン）
    文字列 s の全ての部分文字列を受理する最小の DFA。構築 O(N)（遷移は dict）
    文字は hashable なら何でもよい（文字列でも整数リストでも可）

    sam = SuffixAutomaton(s)         # または SuffixAutomaton() の後に sam.extend(c) で1文字ずつ追加
    sam.contains(t)                  # t が s の部分文字列か  O(|t|)
    sam.count_distinct_substrings()  # 相異なる（空でない）部分文字列の個数  O(状態数)
    sam.count_occurrences(t)         # t が s に現れる回数  初回のみ O(状態数)、以降 O(|t|)
    sam.first_occurrence(t)          # t が最初に現れる開始位置（無ければ -1）
    sam.lcs(t)                       # s と t の最長共通部分文字列 (長さ, t における開始位置)  O(|t|)

    内部（状態 0 が初期状態、状態数は最大 2N）:
      sam.nxt[v]    : 遷移 dict
      sam.link[v]   : suffix link
      sam.length[v] : 状態 v が表す文字列の最大長（最小長は length[link[v]] + 1）
      sam.order()   : length の昇順に並べた状態番号（DAG のトポロジカル順）

    注意: extend で文字を追加したら、count_occurrences の前計算は自動でやり直される。

    使用例:
    """

    def __init__(self, s=()):
        self.nxt = [{}]
        self.link = [-1]
        self.length = [0]
        self.first = [-1]     # first[v] = 状態 v の文字列が最初に現れる終了位置（末尾の添字）
        self.is_clone = [False]
        self.last = 0
        self.n = 0
        self._occ = None
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt = self.nxt
        link = self.link
        length = self.length
        self._occ = None
        cur = len(nxt)
        nxt.append({})
        length.append(length[self.last] + 1)
        link.append(0)
        self.first.append(self.n)
        self.is_clone.append(False)
        self.n += 1
        p = self.last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur
            p = link[p]
        if p != -1:
            q = nxt[p][c]
            if length[p] + 1 == length[q]:
                link[cur] = q
            else:
                clone = len(nxt)
                nxt.append(dict(nxt[q]))
                length.append(length[p] + 1)
                link.append(link[q])
                self.first.append(self.first[q])
                self.is_clone.append(True)
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone
                    p = link[p]
                link[q] = clone
                link[cur] = clone
        self.last = cur

    def order(self):
        length = self.length
        buckets = [0] * (self.n + 2)
        for l in length:
            buckets[l + 1] += 1
        for i in range(self.n + 1):
            buckets[i + 1] += buckets[i]
        res = [0] * len(length)
        for v in range(len(length)):
            l = length[v]
            res[buckets[l]] = v
            buckets[l] += 1
        return res

    def _walk(self, t):
        nxt = self.nxt
        v = 0
        for c in t:
            d = nxt[v]
            if c not in d:
                return -1
            v = d[c]
        return v

    def contains(self, t):
        return self._walk(t) != -1

    def count_distinct_substrings(self):
        length = self.length
        link = self.link
        return sum(length[v] - length[link[v]] for v in range(1, len(length)))

    def count_occurrences(self, t):
        if self._occ is None:
            occ = [0 if c else 1 for c in self.is_clone]
            occ[0] = 0
            link = self.link
            od = self.order()
            for i in range(len(od) - 1, 0, -1):
                v = od[i]
                occ[link[v]] += occ[v]
            # 空文字列は n+1 回現れるとする
            occ[0] = self.n + 1
            self._occ = occ
        v = self._walk(t)
        return 0 if v == -1 else self._occ[v]

    def first_occurrence(self, t):
        v = self._walk(t)
        if v == -1:
            return -1
        return self.first[v] - len(t) + 1

    def lcs(self, t):
        nxt = self.nxt
        link = self.link
        length = self.length
        v = 0
        l = 0
        best = 0
        best_end = 0
        i = 0
        for c in t:
            i += 1
            while v and c not in nxt[v]:
                v = link[v]
                l = length[v]
            if c in nxt[v]:
                v = nxt[v][c]
                l += 1
            if l > best:
                best = l
                best_end = i
        return best, best_end - best
