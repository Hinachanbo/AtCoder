from collections import deque


class AhoCorasick:
    """
    Aho-Corasick（複数パターンの同時検索）
    構築 O(Σ|パターン| × 文字種)、検索 O(|text|)（find_all は + 出現数）

    ac = AhoCorasick()               # 既定は英小文字（char_size=26, base=ord("a")）
    ac = AhoCorasick(k, 0)           # 0..k-1 の整数リストを扱う場合
    pid = ac.add(p)                  # パターンを追加（番号は追加順 0, 1, ...。空文字列は不可）
    ac.build()                       # 追加が終わったら必ず呼ぶ
    ac.count(t)                      # t 中の全パターンの出現回数の合計
    ac.count_each(t)                 # パターンごとの出現回数のリスト
    ac.find_all(t)                   # [(開始位置, パターン番号), ...]（終了位置の昇順）
    ac.move(v, c)                    # 状態 v から文字 c（0..char_size-1 に変換済みの値）で進んだ状態

    オートマトン上の DP 用（build 後）:
      ac.size      : 状態数（根は 0）
      ac.nxt[v * char_size + c] : 遷移先（失敗遷移を含めて全て埋まっている）
      ac.fail[v]   : failure link
      ac.cnt[v]    : 状態 v に来たときに「末尾で一致している」パターンの個数（suffix link を辿った分も含む）
      ac.order     : 根からの BFS 順

    使用例:
    ABC362-G Count Substring Query https://atcoder.jp/contests/abc362/submissions/81397745
    """

    def __init__(self, char_size=26, base=97):
        self.sigma = char_size
        self.base = base
        self.nxt = [-1] * char_size
        self.size = 1
        self.node = []      # node[pid] = パターン pid の末端状態
        self.plen = []      # plen[pid] = パターン pid の長さ
        self.ids = [[]]     # ids[v] = 状態 v でちょうど終わるパターン番号

    def _conv(self, s):
        base = self.base
        if isinstance(s, str):
            return [ord(c) - base for c in s]
        if base:
            return [c - base for c in s]
        return s

    def add(self, p):
        nxt = self.nxt
        sigma = self.sigma
        v = 0
        p = self._conv(p)
        for c in p:
            k = v * sigma + c
            u = nxt[k]
            if u == -1:
                u = nxt[k] = self.size
                self.size += 1
                nxt.extend([-1] * sigma)
                self.ids.append([])
            v = u
        pid = len(self.node)
        self.node.append(v)
        self.plen.append(len(p))
        self.ids[v].append(pid)
        return pid

    def build(self):
        nxt = self.nxt
        sigma = self.sigma
        size = self.size
        ids = self.ids
        fail = [0] * size
        cnt = [len(x) for x in ids]
        # dlink[v] = v の suffix link を辿った先で、最初にパターンの末端になっている状態（無ければ 0）
        dlink = [0] * size
        order = [0]
        q = deque()
        for c in range(sigma):
            u = nxt[c]
            if u == -1:
                nxt[c] = 0
            else:
                q.append(u)
        while q:
            v = q.popleft()
            order.append(v)
            f = fail[v]
            cnt[v] += cnt[f]
            dlink[v] = f if ids[f] else dlink[f]
            vb = v * sigma
            fb = f * sigma
            for c in range(sigma):
                u = nxt[vb + c]
                if u == -1:
                    nxt[vb + c] = nxt[fb + c]
                else:
                    fail[u] = nxt[fb + c]
                    q.append(u)
        self.fail = fail
        self.cnt = cnt
        self.dlink = dlink
        self.order = order

    def move(self, v, c):
        return self.nxt[v * self.sigma + c]

    def count(self, t):
        nxt = self.nxt
        cnt = self.cnt
        sigma = self.sigma
        v = 0
        res = 0
        for c in self._conv(t):
            v = nxt[v * sigma + c]
            res += cnt[v]
        return res

    def count_each(self, t):
        nxt = self.nxt
        sigma = self.sigma
        vis = [0] * self.size
        v = 0
        for c in self._conv(t):
            v = nxt[v * sigma + c]
            vis[v] += 1
        fail = self.fail
        order = self.order
        for i in range(len(order) - 1, 0, -1):
            v = order[i]
            vis[fail[v]] += vis[v]
        return [vis[v] for v in self.node]

    def find_all(self, t):
        nxt = self.nxt
        sigma = self.sigma
        ids = self.ids
        dlink = self.dlink
        plen = self.plen
        res = []
        v = 0
        i = 0
        for c in self._conv(t):
            v = nxt[v * sigma + c]
            i += 1
            u = v if ids[v] else dlink[v]
            while u:
                for pid in ids[u]:
                    res.append((i - plen[pid], pid))
                u = dlink[u]
        return res
