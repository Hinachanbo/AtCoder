def dsu_on_tree(g, root, add, query, remove=None, reset=None):
    """
    DSU on Tree（Sack / マージテク）  非再帰
    「各頂点 v について、v の部分木に含まれる頂点全体の集合に対するクエリ」をまとめて処理する。
    add / remove の呼び出し回数は合計 O(N log N)。

    g      : 隣接リスト（g[v] = 隣接頂点のリスト）
    root   : 根
    add(v)   : 頂点 v をデータ構造に追加する
    query(v) : データ構造に「v の部分木の頂点ちょうど全部」が入った状態で呼ばれる。
               ここで v に対する答えを記録する。
    remove(v): 頂点 v をデータ構造から取り除く（add の逆操作）
    reset()  : データ構造を空にする。remove の代わりに指定できる（どちらか一方は必須）。
               reset は「入っている頂点数」に比例する時間かそれ以下で動くこと
               （毎回大きな配列を作り直すと O(N^2) になる。辞書の clear や、
                 変数を 0 に戻すだけで済む場合に使う）。

    例: 各部分木に含まれる色の種類数
        cnt = [0] * (色数); kinds = 0; ans = [0] * n
        def add(v):
            global kinds
            c = color[v]
            if cnt[c] == 0: kinds += 1
            cnt[c] += 1
        def remove(v):
            global kinds
            c = color[v]
            cnt[c] -= 1
            if cnt[c] == 0: kinds -= 1
        def query(v):
            ans[v] = kinds
        dsu_on_tree(g, 0, add, query, remove)

    使用例:
    """
    n = len(g)
    parent = [-1] * n
    seen = [False] * n
    seen[root] = True
    bfs = [root]
    for v in bfs:
        for to in g[v]:
            if not seen[to]:
                seen[to] = True
                parent[to] = v
                bfs.append(to)
    size = [1] * n
    heavy = [-1] * n
    for i in range(len(bfs) - 1, 0, -1):
        v = bfs[i]
        p = parent[v]
        size[p] += size[v]
        h = heavy[p]
        if h == -1 or size[v] > size[h]:
            heavy[p] = v
    # 行きがけ順（heavy child を直後に置く）: v の部分木 = order[tin[v] : tin[v] + size[v]]
    tin = [0] * n
    for v in bfs:
        cur = tin[v] + 1
        h = heavy[v]
        if h == -1:
            continue
        tin[h] = cur
        cur += size[h]
        p = parent[v]
        for to in g[v]:
            if to != p and to != h:
                tin[to] = cur
                cur += size[to]
    order = [0] * len(bfs)
    for v in bfs:
        order[tin[v]] = v

    # ~v は「v の子を全て処理し終えた後」の処理を表す
    stack = [root]
    while stack:
        v = stack.pop()
        if v >= 0:
            stack.append(~v)
            h = heavy[v]
            if h == -1:
                continue
            # heavy child を最後に処理したいので先に積む
            stack.append(h)
            p = parent[v]
            for to in g[v]:
                if to != p and to != h:
                    stack.append(to)
        else:
            v = ~v
            # この時点でデータ構造には heavy child の部分木だけが入っている
            h = heavy[v]
            if h == -1:
                l = tin[v] + 1
            else:
                l = tin[h] + size[h]
            for i in range(l, tin[v] + size[v]):
                add(order[i])
            add(v)
            query(v)
            p = parent[v]
            if p != -1 and heavy[p] != v:
                # light child: 中身を捨てる
                if reset is not None:
                    reset()
                else:
                    for i in range(tin[v], tin[v] + size[v]):
                        remove(order[i])
