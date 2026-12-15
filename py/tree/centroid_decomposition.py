def find_centroid(g):
    """
    重心
    ABC362-F Perfect Matching on a Tree https://atcoder.jp/contests/abc362/submissions/81397170
    """
    n = len(g)
    par = [-1] * n
    bfs = [0]
    for v in bfs:
        for to in g[v]:
            if to != par[v]:
                par[to] = v
                bfs.append(to)
    size = [1] * n
    for v in reversed(bfs):
        mx = n - size[v]
        for to in g[v]:
            if to != par[v]:
                mx = max(mx, size[to])
        if mx <= n // 2:
            return v
        if par[v] != -1:
            size[par[v]] += size[v]

def centroid_decomposition(g):
    """
    重心分解  O(N log N)。非再帰。森でもよい。

    木から重心を取り除く → 残った各部分木からまた重心を取り除く … を繰り返す。
    「重心を通るパス」だけを各段階で数えれば、全てのパスを O(N log N) で扱える。

    g: 隣接リスト（g[v] = 隣接頂点のリスト）
    戻り値: (order, cpar, cdepth)
      order     : 重心として取り除く順に並べた頂点列（全頂点が1回ずつ現れる。
                  重心木の親は必ず子より前に現れる）
      cpar[v]   : 重心木での親（最上位の重心は -1）
      cdepth[v] : 重心木での深さ（0 始まり、高々 log2(N)）

    ■ 使い方1: 重心ごとに、その重心が担当する連結成分を走査する
        order, cpar, cdepth = centroid_decomposition(g)
        used = [False] * n
        for c in order:
            # この時点で c を含む「used でない頂点だけの連結成分」が c の担当範囲。
            # c から used を越えないように BFS/DFS して、c を通るパスを数える。
            # （同じ子部分木どうしの組を数えないよう、子部分木ごとに 答えに加算→データに追加 の順で）
            for s in g[c]:
                if used[s]:
                    continue
                stack = [s]; par = {s: c}   # 実際は配列で持つ
                ...
            used[c] = True

    ■ 使い方2: 重心木（頂点クエリの更新・取得を O(log N) 個の祖先に分配する）
        v の重心木での祖先を辿る:
            x = v
            while x != -1:
                ...  # dist(v, x) を使って x の持つデータを更新・参照
                x = cpar[x]
        任意の 2 頂点 u, v について、重心木での LCA は元の木の u-v パス上にある。

    使用例:
    """
    n = len(g)
    removed = [False] * n
    cpar = [-1] * n
    cdepth = [0] * n
    order = []
    size = [0] * n
    par = [-1] * n
    seen = [False] * n
    for s0 in range(n):
        if seen[s0]:
            continue
        # (成分内の1頂点, 重心木での親) のスタック
        stack = [(s0, -1)]
        while stack:
            s, cp = stack.pop()
            # s を含む成分を BFS
            comp = [s]
            par[s] = -1
            for v in comp:
                seen[v] = True
                pv = par[v]
                for to in g[v]:
                    if to != pv and not removed[to]:
                        par[to] = v
                        comp.append(to)
            total = len(comp)
            half = total // 2
            # 逆 BFS 順に部分木サイズを求め、重心を探す
            c = s
            for i in range(total - 1, -1, -1):
                v = comp[i]
                sz = 1
                ok = True
                pv = par[v]
                for to in g[v]:
                    if to != pv and not removed[to]:
                        t = size[to]
                        sz += t
                        if t > half:
                            ok = False
                size[v] = sz
                if ok and total - sz <= half:
                    c = v
                    break
            removed[c] = True
            cpar[c] = cp
            cdepth[c] = cdepth[cp] + 1 if cp != -1 else 0
            order.append(c)
            for to in g[c]:
                if not removed[to]:
                    stack.append((to, c))
    return order, cpar, cdepth
