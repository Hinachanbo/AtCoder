def find_cycle_directed(n, edges):
    """
    有向グラフの閉路検出  O(N + M)
    多重辺・自己ループがあってもよい。非再帰。

    edges  : [(u, v), ...]  有向辺 u -> v
    戻り値 : 閉路があれば (頂点列 vs, 辺番号列 es)、無ければ None
             vs[0] -(es[0])-> vs[1] -(es[1])-> ... -> vs[-1] -(es[-1])-> vs[0]
             頂点が重複しない単純閉路を返す。

    res = find_cycle_directed(n, edges)
    if res is not None:
        vs, es = res

    使用例:
    """
    adj = [[] for _ in range(n)]
    for i, e in enumerate(edges):
        adj[e[0]].append(i)
    state = [0] * n  # 0: 未訪問, 1: 探索中（スタック上）, 2: 探索済み
    it = [0] * n
    for s in range(n):
        if state[s]:
            continue
        state[s] = 1
        vs = [s]
        es = []
        while vs:
            v = vs[-1]
            av = adj[v]
            if it[v] < len(av):
                e = av[it[v]]
                it[v] += 1
                to = edges[e][1]
                if state[to] == 0:
                    state[to] = 1
                    vs.append(to)
                    es.append(e)
                elif state[to] == 1:
                    k = vs.index(to)
                    return vs[k:], es[k:] + [e]
            else:
                state[v] = 2
                vs.pop()
                if es:
                    es.pop()
    return None


def find_cycle_undirected(n, edges):
    """
    無向グラフの閉路検出  O(N + M)
    多重辺（長さ2の閉路）・自己ループ（長さ1の閉路）も閉路として検出する。非再帰。

    edges  : [(u, v), ...]  無向辺
    戻り値 : 閉路があれば (頂点列 vs, 辺番号列 es)、無ければ None
             vs[i] と vs[i+1] を es[i] が結び、最後に vs[-1] と vs[0] を es[-1] が結ぶ。
    """
    adj = [[] for _ in range(n)]
    for i, e in enumerate(edges):
        adj[e[0]].append(i)
        if e[0] != e[1]:
            adj[e[1]].append(i)
    seen = [False] * n
    pe = [-1] * n
    it = [0] * n
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        vs = [s]
        es = []
        while vs:
            v = vs[-1]
            av = adj[v]
            if it[v] < len(av):
                e = av[it[v]]
                it[v] += 1
                if e == pe[v]:
                    continue
                ed = edges[e]
                to = ed[0] ^ ed[1] ^ v
                if not seen[to]:
                    seen[to] = True
                    pe[to] = e
                    vs.append(to)
                    es.append(e)
                else:
                    # 無向グラフの DFS では、親辺以外で訪問済みに当たるなら必ずスタック上の祖先
                    k = vs.index(to)
                    return vs[k:], es[k:] + [e]
            else:
                vs.pop()
                if es:
                    es.pop()
    return None


def functional_graph(to):
    """
    Functional Graph（各頂点の出次数がちょうど 1 のグラフ）の分解  O(N)

    to[v] = v の行き先
    戻り値: (cycles, cycle_id, depth, root)
        cycles[c]   = c 番目の閉路の頂点列（to の向きに並ぶ）
        cycle_id[v] = v から辿り着く閉路の番号
        depth[v]    = v から閉路に入るまでの歩数（閉路上なら 0）
        root[v]     = v から辿って最初に着く閉路上の頂点（閉路上なら v 自身）

    cycles, cycle_id, depth, root = functional_graph(to)

    v から k 歩進んだ先は、k < depth[v] ならダブリング等が必要だが、
    k >= depth[v] なら root[v] の閉路内の位置 + (k - depth[v]) を閉路長で割った余りで求まる。
    """
    n = len(to)
    indeg = [0] * n
    for v in range(n):
        indeg[to[v]] += 1
    # 入次数 0 の頂点を削っていくと閉路だけが残る
    removed = [v for v in range(n) if indeg[v] == 0]
    for v in removed:
        t = to[v]
        indeg[t] -= 1
        if indeg[t] == 0:
            removed.append(t)
    cycle_id = [-1] * n
    depth = [0] * n
    root = list(range(n))
    cycles = []
    for s in range(n):
        if indeg[s] == 0 or cycle_id[s] != -1:
            continue
        c = len(cycles)
        cyc = []
        v = s
        while cycle_id[v] == -1:
            cycle_id[v] = c
            cyc.append(v)
            v = to[v]
        cycles.append(cyc)
    for v in reversed(removed):
        t = to[v]
        cycle_id[v] = cycle_id[t]
        depth[v] = depth[t] + 1
        root[v] = root[t]
    return cycles, cycle_id, depth, root
