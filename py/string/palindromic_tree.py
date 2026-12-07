class PalindromicTree:
    """
    回文木（Palindromic Tree / eertree）
    文字列の相異なる回文部分文字列を頂点に持つ木。構築 O(N)（遷移は dict）
    s は文字列でも、ハッシュ可能な値のリストでもよい。

    pt = PalindromicTree(s)          # 後から pt.add(c) で1文字ずつ追加もできる
    頂点 0: 長さ -1 の仮想的な根、頂点 1: 空文字列、頂点 2 以降: 相異なる回文（追加された順）
    pt.size                 # 頂点数（根2つを含む）
    pt.num_distinct()       # 相異なる回文部分文字列の個数 = size - 2
    pt.length[v]            # 頂点 v の回文の長さ
    pt.link[v]              # suffix link（v の真の接尾辞のうち最長の回文）
    pt.depth[v]             # v の接尾辞である（空でない）回文の個数（v 自身を含む）
    pt.end_pos[v]           # v が最初に現れたときの終端位置（s[end_pos-length+1 : end_pos+1] が v の回文）
    pt.suffix_node[i]       # s[:i+1] の最長回文接尾辞の頂点
                            # 「i で終わる回文の個数」= depth[suffix_node[i]]
    pt.count()              # cnt[v] = 回文 v の s 中での出現回数、のリストを返す  O(N)
    pt.total_palindromes()  # 回文である部分文字列の総数（位置が違えば別に数える）
    pt.get(v)               # 頂点 v の回文そのもの（s のスライス。s が文字列でも文字のリストで返る）

    使用例:
    """

    def __init__(self, s=()):
        self.s = []
        self.length = [-1, 0]
        self.link = [0, 0]
        self.depth = [0, 0]
        self.end_pos = [-1, -1]
        self.next = [{}, {}]
        self.freq = [0, 0]       # 「最長回文接尾辞として現れた回数」
        self.suffix_node = []
        self.size = 2
        self.last = 1
        for c in s:
            self.add(c)

    def _find(self, v, i):
        # v から suffix link をたどり、「c + 回文 + c」と伸ばせる頂点を探す（s[i] = c）
        s = self.s
        length = self.length
        link = self.link
        c = s[i]
        while True:
            j = i - 1 - length[v]
            if j >= 0 and s[j] == c:
                return v
            v = link[v]

    def add(self, c):
        """末尾に1文字追加する。新しい回文ができたら True"""
        s = self.s
        i = len(s)
        s.append(c)
        v = self._find(self.last, i)
        nxt = self.next[v]
        created = False
        if c in nxt:
            u = nxt[c]
        else:
            u = self.size
            self.size += 1
            ln = self.length[v] + 2
            self.length.append(ln)
            if ln == 1:
                lk = 1
            else:
                lk = self.next[self._find(self.link[v], i)][c]
            self.link.append(lk)
            self.depth.append(self.depth[lk] + 1)
            self.end_pos.append(i)
            self.next.append({})
            self.freq.append(0)
            nxt[c] = u
            created = True
        self.freq[u] += 1
        self.last = u
        self.suffix_node.append(u)
        return created

    def num_distinct(self):
        return self.size - 2

    def count(self):
        cnt = self.freq[:]
        link = self.link
        # 頂点番号は「suffix link 先 < 自分」なので逆順に足し込めばよい
        for v in range(self.size - 1, 1, -1):
            cnt[link[v]] += cnt[v]
        cnt[0] = cnt[1] = 0
        return cnt

    def total_palindromes(self):
        depth = self.depth
        return sum(depth[v] for v in self.suffix_node)

    def get(self, v):
        e = self.end_pos[v]
        return self.s[e - self.length[v] + 1: e + 1]
