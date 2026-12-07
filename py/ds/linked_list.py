class LinkedList:
    """
    辞書で作る双方向連結リスト。キー指定の挿入・削除・前後の参照が O(1)
    ABC 474-C
    https://atcoder.jp/contests/abc474/submissions/81351685
    ABC 344-E
    https://atcoder.jp/contests/abc344/submissions/81351860
    """
    
    HEAD = object()  # 先頭の番兵
    TAIL = object()  # 末尾の番兵

    def __init__(self, data=()):
        self.nxt = {self.HEAD: self.TAIL}
        self.prv = {self.TAIL: self.HEAD}
        for k in data:
            self.append(k)

    def __len__(self):
        return len(self.nxt) - 1  # HEAD の分を引く

    def __contains__(self, key):
        return key in self.nxt and key is not self.HEAD

    def _link(self, a, key, b):
        # a と b の間に key をつなぐ
        self.nxt[a] = key; self.prv[key] = a
        self.nxt[key] = b; self.prv[b] = key

    def insert_after(self, key, new_key):
        if new_key in self: raise ValueError("duplicate key")
        self._link(key, new_key, self.nxt[key])

    def insert_before(self, key, new_key):
        if new_key in self: raise ValueError("duplicate key")
        self._link(self.prv[key], new_key, key)

    def append(self, key):
        self.insert_before(self.TAIL, key)

    def appendleft(self, key):
        self.insert_after(self.HEAD, key)

    def remove(self, key):
        a, b = self.prv.pop(key), self.nxt.pop(key)
        self.nxt[a] = b; self.prv[b] = a   # 前後を直接つなぐ

    def next(self, key):
        """直後のキー（末尾なら None）"""
        b = self.nxt[key]
        return None if b is self.TAIL else b

    def prev(self, key):
        """直前のキー（先頭なら None）"""
        a = self.prv[key]
        return None if a is self.HEAD else a

    def __iter__(self):
        k = self.nxt[self.HEAD]
        while k is not self.TAIL:
            yield k
            k = self.nxt[k]

    def __repr__(self):
        return f"LinkedList({list(self)})"