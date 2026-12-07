def kruskal(n, edges):
    """
    Kruskal 法（最小全域木）  O(M log M)

    edges  : [(u, v, 重み), ...]  無向辺
    戻り値 : (重みの合計, 採用した辺の番号のリスト)
             グラフが非連結なら最小全域森になる（len(採用辺) < n - 1 で判定できる）

    cost, used = kruskal(n, edges)
    最大全域木は重みを符号反転する。

    使用例:
    """
    par = [-1] * n
    order = sorted(range(len(edges)), key=lambda i: edges[i][2])
    cost = 0
    used = []
    rest = n - 1
    for i in order:
        a, b, c = edges[i]
        while par[a] >= 0:
            if par[par[a]] >= 0:
                par[a] = par[par[a]]
            a = par[a]
        while par[b] >= 0:
            if par[par[b]] >= 0:
                par[b] = par[par[b]]
            b = par[b]
        if a == b:
            continue
        if par[a] > par[b]:
            a, b = b, a
        par[a] += par[b]
        par[b] = a
        cost += c
        used.append(i)
        rest -= 1
        if rest == 0:
            break
    return cost, used
