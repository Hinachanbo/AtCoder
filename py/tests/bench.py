"""
最大サイズでの速度計測（PyPy で実行する）
    pypy3 py/tests/bench.py [絞り込み文字列]
目安: AtCoder の制限時間は 2〜3 秒が多い。1 秒以内なら安心、2 秒超は要注意。
"""
import random
import sys
import time

from _load import load

random.seed(12345)
MOD = 998244353
pat = sys.argv[1] if len(sys.argv) > 1 else ""
results = []


def bench(name):
    def deco(f):
        if pat in name:
            t = time.time()
            f()
            dt = time.time() - t
            results.append((name, dt))
            print(f"{dt:6.2f}s  {name}", flush=True)
        return f
    return deco


N = 200000


@bench("segtree: N=Q=2e5 set+prod (min)")
def _():
    m = load("ds/segtree")
    seg = m.SegTree(min, 1 << 60, [random.randrange(10**9) for _ in range(N)])
    rr = random.randrange
    for _ in range(N):
        seg.set(rr(N), rr(10**9))
        l = rr(N)
        r = rr(l, N) + 1
        seg.prod(l, r)


@bench("lazy_segtree: N=Q=2e5 range add + range min")
def _():
    m = load("ds/lazy_segtree")
    seg = m.LazySegTree(min, 1 << 60, lambda f, x: f + x, lambda f, g: f + g, 0, [0] * N)
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        seg.apply(l, r, rr(1000))
        l = rr(N)
        r = rr(l, N) + 1
        seg.prod(l, r)


@bench("lazy_segtree: N=Q=2e5 range affine + range sum (packed)")
def _():
    m = load("ds/lazy_segtree")
    MASK = (1 << 32) - 1

    def op(a, b):
        return (((a >> 32) + (b >> 32)) % MOD << 32) | ((a & MASK) + (b & MASK))

    def mapping(f, x):
        return (((f >> 32) * (x >> 32) + (f & MASK) * (x & MASK)) % MOD << 32) | (x & MASK)

    def comp(f, g):
        a = f >> 32
        return ((a * (g >> 32) % MOD) << 32) | ((a * (g & MASK) + (f & MASK)) % MOD)

    seg = m.LazySegTree(op, 0, mapping, comp, 1 << 32, [(random.randrange(MOD) << 32) | 1 for _ in range(N)])
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        seg.apply(l, r, (rr(1, MOD) << 32) | rr(MOD))
        l = rr(N)
        r = rr(l, N) + 1
        seg.prod(l, r)


@bench("lazy_segtree: N=Q=2e5 RangeAddRangeMin (specialized)")
def _():
    m = load("ds/lazy_segtree")
    seg = m.RangeAddRangeMin(N)
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        seg.apply(l, r, rr(1000))
        l = rr(N)
        r = rr(l, N) + 1
        seg.prod(l, r)


@bench("lazy_segtree: N=Q=2e5 RangeAffineRangeSum (specialized)")
def _():
    m = load("ds/lazy_segtree")
    seg = m.RangeAffineRangeSum([random.randrange(MOD) for _ in range(N)])
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        seg.apply(l, r, rr(1, MOD), rr(MOD))
        l = rr(N)
        r = rr(l, N) + 1
        seg.prod(l, r)


@bench("fenwick_tree: N=2e5, Q=1e6 add+sum")
def _():
    m = load("ds/fenwick_tree")
    bit = m.FenwickTree(N)
    rr = random.randrange
    for _ in range(500000):
        bit.add(rr(N), 1)
        bit.sum(rr(N))


@bench("union_find: N=1e6, Q=1e6")
def _():
    m = load("ds/union_find")
    n = 10**6
    uf = m.UnionFind(n)
    rr = random.randrange
    for _ in range(n):
        uf.merge(rr(n), rr(n))


@bench("sorted_multiset: 2e5 add + 2e5 query + 2e5 discard")
def _():
    m = load("ds/sorted_multiset")
    s = m.SortedMultiset()
    xs = [random.randrange(10**9) for _ in range(N)]
    for x in xs:
        s.add(x)
    for x in xs:
        s.ge(x + 1)
        s.index(x)
    for k in range(0, N, 7):
        s[k % len(s)]
    for x in xs:
        s.discard(x)


@bench("segtree_beats: N=Q=2e5 chmin/chmax/add/sum")
def _():
    m = load("ds/segtree_beats")
    seg = m.SegTreeBeats([random.randrange(10**9) for _ in range(N)])
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        t = rr(4)
        if t == 0:
            seg.chmin(l, r, rr(10**9))
        elif t == 1:
            seg.chmax(l, r, rr(10**9))
        elif t == 2:
            seg.add(l, r, rr(-1000, 1000))
        else:
            seg.sum(l, r)


@bench("wavelet_matrix: N=Q=2e5 build + kth + range_freq")
def _():
    m = load("ds/wavelet_matrix")
    wm = m.WaveletMatrix([random.randrange(10**9) for _ in range(N)])
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        wm.kth_smallest(l, r, rr(r - l))
        wm.range_freq(l, r, 10**8, 9 * 10**8)


@bench("mo: N=Q=2e5 distinct count (callback)")
def _():
    m = load("ds/mo")
    a = [random.randrange(N) for _ in range(N)]
    mo = m.Mo(N)
    rr = random.randrange
    for _ in range(N):
        l = rr(N)
        r = rr(l, N) + 1
        mo.add(l, r)
    cnt = [0] * N
    cur = [0]
    ans = [0] * N

    def add(i):
        v = a[i]
        if cnt[v] == 0:
            cur[0] += 1
        cnt[v] += 1

    def erase(i):
        v = a[i]
        cnt[v] -= 1
        if cnt[v] == 0:
            cur[0] -= 1

    def out(q):
        ans[q] = cur[0]

    mo.run(add, erase, out)


@bench("dijkstra: N=2e5, M=5e5")
def _():
    m = load("graph/dijkstra")
    M = 500000
    adj = [[] for _ in range(N)]
    rr = random.randrange
    for i in range(1, N):
        p = rr(i)
        w = rr(10**9)
        adj[p].append((i, w))
        adj[i].append((p, w))
    for _ in range(M - N):
        u = rr(N)
        v = rr(N)
        w = rr(10**9)
        adj[u].append((v, w))
        adj[v].append((u, w))
    m.dijkstra(N, adj, 0)


@bench("scc: N=5e5, M=5e5")
def _():
    m = load("graph/scc")
    n = 500000
    adj = [[] for _ in range(n)]
    rr = random.randrange
    for _ in range(n):
        adj[rr(n)].append(rr(n))
    m.scc(n, adj)


@bench("max_flow: grid 100x100 unit-ish capacities")
def _():
    m = load("graph/max_flow")
    H = W = 100
    mf = m.MaxFlow(H * W + 2)
    s = H * W
    t = s + 1
    rr = random.randrange
    for i in range(H):
        for j in range(W):
            v = i * W + j
            if j == 0:
                mf.add_edge(s, v, rr(1, 100))
            if j == W - 1:
                mf.add_edge(v, t, rr(1, 100))
            if j + 1 < W:
                mf.add_edge(v, v + 1, rr(1, 100))
                mf.add_edge(v + 1, v, rr(1, 100))
            if i + 1 < H:
                mf.add_edge(v, v + W, rr(1, 100))
                mf.add_edge(v + W, v, rr(1, 100))
    mf.flow(s, t)


@bench("bipartite_matching: L=R=1e5, M=2e5")
def _():
    m = load("graph/bipartite_matching")
    n = 100000
    bm = m.BipartiteMatching(n, n)
    rr = random.randrange
    for _ in range(200000):
        bm.add_edge(rr(n), rr(n))
    bm.solve()


@bench("min_cost_flow: N=500, M=5000, assignment-like")
def _():
    m = load("graph/min_cost_flow")
    n = 250
    mcf = m.MinCostFlow(2 * n + 2)
    s = 2 * n
    t = s + 1
    rr = random.randrange
    for i in range(n):
        mcf.add_edge(s, i, 1, 0)
        mcf.add_edge(n + i, t, 1, 0)
        for _ in range(18):
            mcf.add_edge(i, n + rr(n), 1, rr(10**6))
    mcf.flow(s, t)


def _random_tree(n):
    g = [[] for _ in range(n)]
    rr = random.randrange
    for i in range(1, n):
        p = rr(max(0, i - 5), i)
        g[p].append(i)
        g[i].append(p)
    return g


@bench("hld + segtree: N=Q=2e5 path sum (deep tree)")
def _():
    m = load("tree/hld")
    sg = load("ds/segtree")
    g = _random_tree(N)
    hld = m.HLD(g)
    seg = sg.SegTree(lambda a, b: a + b, 0, [1] * N)
    rr = random.randrange
    for _ in range(N):
        seg.set(hld.pos[rr(N)], rr(100))
        s = 0
        for l, r in hld.path(rr(N), rr(N)):
            s += seg.prod(l, r)


@bench("lca: N=Q=5e5")
def _():
    m = load("tree/lca")
    n = 500000
    g = _random_tree(n)
    lca = m.LCA(g)
    rr = random.randrange
    for _ in range(n):
        lca.lca(rr(n), rr(n))


@bench("convolution: 2^19 x 2^19 (mod 998244353)")
def _():
    m = load("math/convolution")
    n = 1 << 19
    a = [random.randrange(MOD) for _ in range(n)]
    b = [random.randrange(MOD) for _ in range(n)]
    m.convolution(a, b)


@bench("convolution_mod: 2^18 x 2^18 (mod 1e9+7)")
def _():
    m = load("math/convolution")
    n = 1 << 18
    a = [random.randrange(10**9 + 7) for _ in range(n)]
    b = [random.randrange(10**9 + 7) for _ in range(n)]
    m.convolution_mod(a, b, 10**9 + 7)


def _fps(n):
    return [random.randrange(1, MOD) for _ in range(n)]


@bench("fps_inv: N=5e5")
def _():
    load("math/fps").fps_inv(_fps(500000))


@bench("fps_log: N=5e5")
def _():
    f = _fps(500000)
    f[0] = 1
    load("math/fps").fps_log(f)


@bench("fps_exp: N=5e5")
def _():
    f = _fps(500000)
    f[0] = 0
    load("math/fps").fps_exp(f)


@bench("fps_pow: N=5e5")
def _():
    load("math/fps").fps_pow(_fps(500000), 10**9)


@bench("fps_sqrt: N=5e5")
def _():
    f = _fps(500000)
    f[0] = 1
    load("math/fps").fps_sqrt(f)


@bench("suffix_array + lcp: N=5e5")
def _():
    m = load("string/suffix_array")
    s = "".join(random.choice("ab") for _ in range(500000))
    sa = m.suffix_array(s)
    m.lcp_array(s, sa)


@bench("prime: sieve 1e7")
def _():
    load("math/prime").primes_upto(10**7)


@bench("fast_factorize: 1e18 級 x 200")
def _():
    m = load("math/fast_factorize")
    for _ in range(200):
        m.factorize(random.randrange(10**17, 10**18))


@bench("matrix: 200x200 mat_mul x 3")
def _():
    m = load("math/matrix")
    n = 200
    a = [[random.randrange(MOD) for _ in range(n)] for _ in range(n)]
    for _ in range(3):
        m.mat_mul(a, a, MOD)


@bench("offline_rectangle: static_rectangle_sum N=Q=2e5")
def _():
    m = load("ds/offline_rectangle")
    rr = random.randrange
    C = 10**9
    pts = [(rr(C), rr(C), rr(C)) for _ in range(N)]
    qs = []
    for _ in range(N):
        xl = rr(C)
        yl = rr(C)
        qs.append((xl, yl, rr(xl, C) + 1, rr(yl, C) + 1))
    m.static_rectangle_sum(pts, qs)


@bench("offline_rectangle: PointAddRectangleSum add=1e5 query=1e5")
def _():
    m = load("ds/offline_rectangle")
    rr = random.randrange
    C = 10**9
    pr = m.PointAddRectangleSum()
    for _ in range(100000):
        pr.add(rr(C), rr(C), rr(C))
        xl = rr(C)
        yl = rr(C)
        pr.query(xl, yl, rr(xl, C) + 1, rr(yl, C) + 1)
    pr.solve()


@bench("offline_rectangle: range_count_distinct N=Q=5e5")
def _():
    m = load("ds/offline_rectangle")
    rr = random.randrange
    n = 500000
    a = [rr(n) for _ in range(n)]
    qs = []
    for _ in range(n):
        l = rr(n)
        qs.append((l, rr(l, n) + 1))
    m.range_count_distinct(a, qs)


print("\n遅い順:")
for name, dt in sorted(results, key=lambda x: -x[1])[:10]:
    print(f"{dt:6.2f}s  {name}")
