import random

_MOD = (1 << 61) - 1
# 高さごとの乱数。別々の木どうしでハッシュを比較できるよう、全呼び出しで共有する
_RAND = []


def rooted_tree_hash(g, root=0):
    """
    根付き木の同型ハッシュ（部分木ごと）
    2つの根付き木が同型（子の順番を無視して同じ形） ⇔ ハッシュが一致（高確率）。

    g   : 隣接リスト（無向。g[v] = [隣接頂点, ...]）
    root: 根
    戻り値: h[v] = v を根とする部分木のハッシュ（0 <= h[v] < 2^61 - 1）
            木全体のハッシュは h[root]。
            別の木（別の呼び出し）のハッシュとも比較してよい。
    計算量: O(N)。非再帰。

    方式: 高さ d の頂点 v について  h[v] = Π_{子 c} (h[c] + R[d])  mod (2^61 - 1)   （R は高さごとの乱数）

    例: 同型な部分木の種類数
      len(set(rooted_tree_hash(g, 0)))

    使用例:
    """
    n = len(g)
    par = [-1] * n
    order = []
    stack = [root]
    par[root] = root
    while stack:
        v = stack.pop()
        order.append(v)
        for c in g[v]:
            if par[c] == -1:
                par[c] = v
                stack.append(c)
    par[root] = -1
    height = [0] * n
    for v in reversed(order):
        p = par[v]
        if p != -1 and height[p] < height[v] + 1:
            height[p] = height[v] + 1
    rand = _RAND
    while len(rand) <= height[root]:
        rand.append(random.randrange(1, _MOD))
    mod = _MOD
    h = [1] * n
    for v in reversed(order):
        p = par[v]
        if p != -1:
            h[p] = h[p] * (h[v] + rand[height[p]]) % mod
    return h


def tree_centroids(g):
    """木の重心（1個または2個）を返す。O(N)。非再帰。"""
    n = len(g)
    par = [-1] * n
    order = []
    stack = [0]
    par[0] = 0
    while stack:
        v = stack.pop()
        order.append(v)
        for c in g[v]:
            if par[c] == -1:
                par[c] = v
                stack.append(c)
    par[0] = -1
    size = [1] * n
    worst = [0] * n  # v を取り除いたときの最大成分のサイズ
    for v in reversed(order):
        p = par[v]
        if n - size[v] > worst[v]:
            worst[v] = n - size[v]
        if p != -1:
            size[p] += size[v]
            if size[v] > worst[p]:
                worst[p] = size[v]
    return [v for v in range(n) if 2 * worst[v] <= n]


def tree_hash(g):
    """
    根なし木の同型ハッシュ
    2つの木が同型 ⇔ ハッシュが一致（高確率）。
    重心（1個か2個）を根とした根付き木ハッシュのうち小さいほうを返す。

    g: 隣接リスト（無向・連結・N >= 1）
    計算量: O(N)

    使用例:
    """
    return min(rooted_tree_hash(g, c)[c] for c in tree_centroids(g))
