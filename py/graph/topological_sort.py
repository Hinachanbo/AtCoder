from heapq import heapify, heappop, heappush


def topological_sort(n, adj):
    """
    トポロジカルソート（Kahn 法）  O(N + M)

    adj[v] = [行き先, ...]  有向辺 v -> 行き先
    戻り値: 頂点の並び（辺 u -> v があれば u が v より前）。閉路があれば None

    order = topological_sort(n, adj)
    len(order) == n なので、DAG 判定にも使える（None かどうか）。

    使用例:
    """
    indeg = [0] * n
    for v in range(n):
        for to in adj[v]:
            indeg[to] += 1
    order = [v for v in range(n) if indeg[v] == 0]
    for v in order:  # 走査中に末尾へ追加していく
        for to in adj[v]:
            indeg[to] -= 1
            if indeg[to] == 0:
                order.append(to)
    return order if len(order) == n else None


def topological_sort_lex_min(n, adj):
    """
    辞書順最小のトポロジカルソート  O((N + M) log N)
    閉路があれば None
    """
    indeg = [0] * n
    for v in range(n):
        for to in adj[v]:
            indeg[to] += 1
    hq = [v for v in range(n) if indeg[v] == 0]
    heapify(hq)
    order = []
    while hq:
        v = heappop(hq)
        order.append(v)
        for to in adj[v]:
            indeg[to] -= 1
            if indeg[to] == 0:
                heappush(hq, to)
    return order if len(order) == n else None


def is_unique_topological_order(n, adj):
    """トポロジカル順序が一意か（= 全頂点を通るパスがあるか）  O(N + M)。閉路があれば False"""
    order = topological_sort(n, adj)
    if order is None:
        return False
    for i in range(n - 1):
        if order[i + 1] not in adj[order[i]]:
            return False
    return True
