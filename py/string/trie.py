class Trie:
    """
    Trie 木（配列ベース）
    文字列の多重集合を管理する。各操作 O(|s|)

    t = Trie()                      # 既定は英小文字（char_size=26, base=ord("a")）
    t = Trie(2, ord("0"))           # "0"/"1" の文字列
    t = Trie(k, 0)                  # 0..k-1 の整数リストを入れる場合
    t.add(s)                        # s を追加し、末端の頂点番号を返す
    t.remove(s)                     # s を1個削除。あれば True
    t.count(s)                      # s と一致する文字列の個数
    t.count_prefix(s)               # s を接頭辞に持つ文字列の個数（s 自身も含む）
    t.count_prefix_of(s)            # s の接頭辞になっている文字列の個数（s 自身も含む）
    s in t / len(t)                 # len は入っている文字列の総数
    t.find(s)                       # s に対応する頂点番号（辿れなければ -1。削除済みの頂点も辿れる）

    頂点 v について:
      t.nxt[v * char_size + c] : 文字 c の子（無ければ -1）。根は 0
      t.cnt[v]                 : v を通る文字列の個数（= v に対応する接頭辞を持つ文字列の個数）
      t.end[v]                 : v で終わる文字列の個数
    Trie 上の DP をしたいときはこれらを直接触る。

    使用例:
    """

    def __init__(self, char_size=26, base=97):
        self.sigma = char_size
        self.base = base
        self.nxt = [-1] * char_size
        self.cnt = [0]
        self.end = [0]

    def _conv(self, s):
        base = self.base
        if isinstance(s, str):
            return [ord(c) - base for c in s]
        if base:
            return [c - base for c in s]
        return s

    def __len__(self):
        return self.cnt[0]

    def add(self, s):
        nxt = self.nxt
        cnt = self.cnt
        end = self.end
        sigma = self.sigma
        v = 0
        cnt[0] += 1
        for c in self._conv(s):
            k = v * sigma + c
            u = nxt[k]
            if u == -1:
                u = nxt[k] = len(cnt)
                cnt.append(0)
                end.append(0)
                nxt.extend([-1] * sigma)
            v = u
            cnt[v] += 1
        end[v] += 1
        return v

    def _find_conv(self, s):
        # 変換済みの列で辿る
        nxt = self.nxt
        sigma = self.sigma
        v = 0
        for c in s:
            v = nxt[v * sigma + c]
            if v == -1:
                return -1
        return v

    def find(self, s):
        return self._find_conv(self._conv(s))

    def count(self, s):
        v = self.find(s)
        return 0 if v == -1 else self.end[v]

    def __contains__(self, s):
        return self.count(s) > 0

    def count_prefix(self, s):
        v = self.find(s)
        return 0 if v == -1 else self.cnt[v]

    def count_prefix_of(self, s):
        nxt = self.nxt
        end = self.end
        sigma = self.sigma
        v = 0
        res = end[0]
        for c in self._conv(s):
            v = nxt[v * sigma + c]
            if v == -1:
                break
            res += end[v]
        return res

    def remove(self, s):
        s = self._conv(s)
        v = self._find_conv(s)
        if v == -1 or self.end[v] == 0:
            return False
        nxt = self.nxt
        cnt = self.cnt
        sigma = self.sigma
        self.end[v] -= 1
        v = 0
        cnt[0] -= 1
        for c in s:
            v = nxt[v * sigma + c]
            cnt[v] -= 1
        return True
