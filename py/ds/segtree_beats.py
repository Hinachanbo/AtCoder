class SegTreeBeats:
    """
    Segment Tree Beats  0-indexed・半開区間
    区間 chmin / chmax / 加算 / 代入 と、区間 和 / 最大 / 最小
    各操作ならし O(log^2 N)（加算を使わなければ O(log N)）

    seg = SegTreeBeats(配列)
    seg.chmin(l, r, x)        # a[i] = min(a[i], x)
    seg.chmax(l, r, x)        # a[i] = max(a[i], x)
    seg.add(l, r, x)          # a[i] += x
    seg.update(l, r, x)       # a[i] = x
    seg.sum(l, r)
    seg.max(l, r)             # 空区間なら -INF
    seg.min(l, r)             # 空区間なら  INF

    値の絶対値は INF (= 2**61) 未満であること。

    使用例:
    """

    INF = 1 << 61

    # 1ノード = 8要素を1本のリストに並べて持つ（ノード k の先頭は 8k）。
    # 兄弟が隣り合うのでキャッシュに乗りやすく、項目ごとに別のリストを持つより数倍速い。
    #   +0: 最大値        +1: 2番目に大きい値（厳密に小さい）  +2: 最大値の個数
    #   +3: 最小値        +4: 2番目に小さい値                  +5: 最小値の個数
    #   +6: 和            +7: 加算の遅延

    def __init__(self, a):
        INF = self.INF
        n = len(a)
        self.n = n
        log = max(1, (n - 1).bit_length())
        size = 1 << log
        self.log = log
        self.size = size
        d = [-INF, -INF, 0, INF, INF, 0, 0, 0] * (2 * size)
        ln = [0] * (2 * size)        # 区間内の実要素数（番兵の葉は 0）
        b = size << 3
        for i in range(n):
            v = a[i]
            d[b] = d[b + 3] = d[b + 6] = v
            d[b + 2] = d[b + 5] = 1
            ln[size + i] = 1
            b += 8
        self.d = d
        self.ln = ln
        for k in range(size - 1, 0, -1):
            ln[k] = ln[2 * k] + ln[2 * k + 1]
            self._update(k)

    # ---- 内部処理 ----
    def _update(self, k):
        # 子から再計算。分岐を使わずビット演算で書いている:
        # (p - q) >> 63 は p < q のとき -1（全ビット1）、そうでなければ 0 になるので、& で選択できる。
        # PyPy の JIT はデータ依存の分岐が多いと極端に遅くなるため（素直な if 版の数倍遅い）。
        d = self.d
        INF = self.INF
        b = k << 3
        l = b << 1
        r = l + 8
        d[b + 6] = d[l + 6] + d[r + 6]
        x = d[l]
        y = d[r]
        g = (y - x) >> 63          # x > y
        s = (x - y) >> 63          # x < y
        d[b] = y + ((x - y) & g)
        d[b + 2] = (d[l + 2] & ~s) + (d[r + 2] & ~g)
        # 2番目 = max(左の2番目, 右の2番目, 最大値が異なるなら小さい方)
        c = (x & s) | (y & g) | (-INF & ~(s | g))
        m = d[l + 1]
        t = d[r + 1]
        m += (t - m) & ((m - t) >> 63)
        d[b + 1] = m + ((c - m) & ((m - c) >> 63))
        x = d[l + 3]
        y = d[r + 3]
        g = (x - y) >> 63          # x < y
        s = (y - x) >> 63          # x > y
        d[b + 3] = y + ((x - y) & g)
        d[b + 5] = (d[l + 5] & ~s) + (d[r + 5] & ~g)
        c = (x & s) | (y & g) | (INF & ~(s | g))
        m = d[l + 4]
        t = d[r + 4]
        m += (t - m) & ((t - m) >> 63)
        d[b + 4] = m + ((c - m) & ((c - m) >> 63))

    def _down(self, c, n, x, hi, lo):
        # 先頭が c の子ノード（実要素数 n）に、親の情報（加算 x、最大値 hi、最小値 lo）を反映する（分岐なし）
        d = self.d
        INF = self.INF
        # --- 加算（番兵だけのノードには足さない。2番目の値が無い = ±INF のときも足さない）
        x &= -n >> 63
        mx = d[c] + x
        t = d[c + 1]
        smx = t + (x & ((-INF - t) >> 63))
        mn = d[c + 3] + x
        t = d[c + 4]
        smn = t + (x & ((t - INF) >> 63))
        sm = d[c + 6] + x * n
        d[c + 7] += x
        # --- 親の最大値 hi より大きい最大値を hi に下げる
        t = hi - mx
        t &= t >> 63               # min(hi - mx, 0)
        sm += t * d[c + 2]
        z = mx ^ mn
        mn2 = mn + (t & ~((z | -z) >> 63))       # 最大値 == 最小値 なら最小値も動く
        z = mx ^ smn
        smn += t & ~((z | -z) >> 63)             # 最大値 == 2番目に小さい値 なら一緒に動く
        mx += t
        mn = mn2
        # --- 親の最小値 lo より小さい最小値を lo に上げる
        t = lo - mn
        t &= (mn - lo) >> 63       # max(lo - mn, 0)
        sm += t * d[c + 5]
        z = mn ^ mx
        mx2 = mx + (t & ~((z | -z) >> 63))
        z = mn ^ smx
        smx += t & ~((z | -z) >> 63)
        d[c] = mx2
        d[c + 1] = smx
        d[c + 3] = mn + t
        d[c + 4] = smn
        d[c + 6] = sm

    def _push(self, k):
        d = self.d
        ln = self.ln
        b = k << 3
        x = d[b + 7]
        hi = d[b]
        lo = d[b + 3]
        c = b << 1
        # 子に伝えるものが無ければ何もしない（判定も分岐1回にまとめている）
        if x | (((hi - d[c]) | (hi - d[c + 8]) | (d[c + 3] - lo) | (d[c + 11] - lo)) >> 63) == 0:
            return
        d[b + 7] = 0
        self._down(c, ln[2 * k], x, hi, lo)
        self._down(c + 8, ln[2 * k + 1], x, hi, lo)

    # 注意: ループを含む処理を小さな関数に分けると PyPy では逆に遅くなるので、
    #       push / update のループは _apply と各クエリの中に直接書いている。

    def _chmin_down(self, k, x):
        # ノード k の全体に chmin したいが、2番目の値をまたぐので子へ降りる
        d = self.d
        st = [k]
        while st:
            k = st.pop()
            if k < 0:
                self._update(~k)
                continue
            b = k << 3
            y = d[b]
            if y <= x:
                continue
            if d[b + 1] < x:
                d[b + 6] += (x - y) * d[b + 2]
                if y == d[b + 3]:
                    d[b + 3] = x
                elif y == d[b + 4]:
                    d[b + 4] = x
                d[b] = x
                continue
            self._push(k)
            st.append(~k)
            st.append(2 * k)
            st.append(2 * k + 1)

    def _chmax_down(self, k, x):
        d = self.d
        st = [k]
        while st:
            k = st.pop()
            if k < 0:
                self._update(~k)
                continue
            b = k << 3
            y = d[b + 3]
            if y >= x:
                continue
            if d[b + 4] > x:
                d[b + 6] += (x - y) * d[b + 5]
                if y == d[b]:
                    d[b] = x
                elif y == d[b + 1]:
                    d[b + 1] = x
                d[b + 3] = x
                continue
            self._push(k)
            st.append(~k)
            st.append(2 * k)
            st.append(2 * k + 1)

    def _node_chmin(self, k, x):
        # ノード k の全体に chmin
        d = self.d
        b = k << 3
        y = d[b]
        if y <= x:
            return
        if d[b + 1] < x:
            # 最大値だけが x を超えている → 最大値を x にするだけでよい
            d[b + 6] += (x - y) * d[b + 2]
            if y == d[b + 3]:
                d[b + 3] = x
            elif y == d[b + 4]:
                d[b + 4] = x
            d[b] = x
            return
        self._chmin_down(k, x)

    def _node_chmax(self, k, x):
        d = self.d
        b = k << 3
        y = d[b + 3]
        if y >= x:
            return
        if d[b + 4] > x:
            d[b + 6] += (x - y) * d[b + 5]
            if y == d[b]:
                d[b] = x
            elif y == d[b + 1]:
                d[b + 1] = x
            d[b + 3] = x
            return
        self._chmax_down(k, x)

    def _node_add(self, k, x):
        n = self.ln[k]
        if n == 0:
            return
        d = self.d
        INF = self.INF
        b = k << 3
        d[b] += x
        if d[b + 1] != -INF:
            d[b + 1] += x
        d[b + 3] += x
        if d[b + 4] != INF:
            d[b + 4] += x
        d[b + 6] += x * n
        d[b + 7] += x

    def _apply(self, l, r, x, f):
        # 遅延セグ木と同じ流れ: 上から push → O(log N) 個のノードに f を適用 → 下から update
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        l2 = l
        r2 = r
        while l < r:
            if l & 1:
                f(l, x)
                l += 1
            if r & 1:
                r -= 1
                f(r, x)
            l >>= 1
            r >>= 1
        l = l2
        r = r2
        update = self._update
        for i in range(1, self.log + 1):
            if ((l >> i) << i) != l:
                update(l >> i)
            if ((r >> i) << i) != r:
                update((r - 1) >> i)

    # ---- 更新 ----
    def chmin(self, l, r, x):
        if l < r:
            self._apply(l, r, x, self._node_chmin)

    def chmax(self, l, r, x):
        if l < r:
            self._apply(l, r, x, self._node_chmax)

    def add(self, l, r, x):
        if l < r and x:
            self._apply(l, r, x, self._node_add)

    def update(self, l, r, x):
        # 「x 以下にしてから x 以上にする」と全要素が x になる
        self.chmin(l, r, x)
        self.chmax(l, r, x)

    # ---- 取得 ----
    def sum(self, l, r):
        if l >= r:
            return 0
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        d = self.d
        res = 0
        while l < r:
            if l & 1:
                res += d[(l << 3) + 6]
                l += 1
            if r & 1:
                r -= 1
                res += d[(r << 3) + 6]
            l >>= 1
            r >>= 1
        return res

    def max(self, l, r):
        res = -self.INF
        if l >= r:
            return res
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        d = self.d
        while l < r:
            if l & 1:
                if d[l << 3] > res:
                    res = d[l << 3]
                l += 1
            if r & 1:
                r -= 1
                if d[r << 3] > res:
                    res = d[r << 3]
            l >>= 1
            r >>= 1
        return res

    def min(self, l, r):
        res = self.INF
        if l >= r:
            return res
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        d = self.d
        while l < r:
            if l & 1:
                if d[(l << 3) + 3] < res:
                    res = d[(l << 3) + 3]
                l += 1
            if r & 1:
                r -= 1
                if d[(r << 3) + 3] < res:
                    res = d[(r << 3) + 3]
            l >>= 1
            r >>= 1
        return res
