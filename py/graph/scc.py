def scc(n, adj):
    """
    強連結成分分解（Tarjan、非再帰）  O(N + M)

    adj[v] = [行き先, ...]  有向辺 v -> 行き先
    戻り値: (成分数 k, comp)
            comp[v] = 頂点 v が属する成分の番号（0 .. k-1）
            成分番号はトポロジカル順（辺 u -> v があれば comp[u] <= comp[v]）

    k, comp = scc(n, adj)
    groups = scc_groups(n, adj)          # 成分ごとの頂点リスト（トポロジカル順）
    k, comp, dag = scc_dag(n, adj)       # 成分を1頂点に潰した DAG

    使用例:
    """
    now = 0
    k = 0
    visited = []
    low = [0] * n
    order = [-1] * n
    comp = [0] * n
    it = [0] * n
    for s in range(n):
        if order[s] != -1:
            continue
        order[s] = low[s] = now
        now += 1
        visited.append(s)
        stack = [s]
        while stack:
            v = stack[-1]
            av = adj[v]
            if it[v] < len(av):
                to = av[it[v]]
                it[v] += 1
                if order[to] == -1:
                    order[to] = low[to] = now
                    now += 1
                    visited.append(to)
                    stack.append(to)
                elif order[to] < low[v]:
                    low[v] = order[to]
            else:
                stack.pop()
                if low[v] == order[v]:
                    while True:
                        u = visited.pop()
                        order[u] = n  # 確定済み。以後 low の更新に使われない
                        comp[u] = k
                        if u == v:
                            break
                    k += 1
                if stack:
                    p = stack[-1]
                    if low[v] < low[p]:
                        low[p] = low[v]
    # Tarjan は逆トポロジカル順に成分が確定するので反転
    for v in range(n):
        comp[v] = k - 1 - comp[v]
    return k, comp


def scc_groups(n, adj):
    """強連結成分ごとの頂点リスト（トポロジカル順）"""
    k, comp = scc(n, adj)
    groups = [[] for _ in range(k)]
    for v in range(n):
        groups[comp[v]].append(v)
    return groups


def scc_dag(n, adj):
    """
    強連結成分を1頂点に潰した DAG を作る  O(N + M)
    戻り値: (k, comp, dag)   dag[c] = [行き先の成分, ...]（多重辺・自己ループは除去済み）
    成分番号がトポロジカル順なので、c = 0..k-1 の順に DP できる。
    """
    k, comp = scc(n, adj)
    dag = [[] for _ in range(k)]
    for v in range(n):
        cv = comp[v]
        for to in adj[v]:
            ct = comp[to]
            if cv != ct:
                dag[cv].append(ct)
    for c in range(k):
        if dag[c]:
            dag[c] = list(set(dag[c]))
    return k, comp, dag
