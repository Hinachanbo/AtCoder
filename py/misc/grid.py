from collections import deque

"""
    グリッド関連

    DIR4 / DIR8                     : 4近傍 / 8近傍の (di, dj)
    grid_bfs(grid, starts, wall="#", dirs=DIR4)
                                    : グリッド上の BFS。dist[i][j]（到達不能は -1）を返す  O(HW)
                                      starts は (i, j) 1個、または (i, j) のリスト（多始点）
                                      grid は文字列のリストでも、リストのリストでもよい
    grid_find(grid, ch)             : ch のあるマス (i, j) を1つ返す（無ければ None）
    grid_find_all(grid, ch)         : ch のあるマスを全て返す
    rotate_cw(grid)                 : 時計回りに 90 度回転
    rotate_ccw(grid)                : 反時計回りに 90 度回転
    rotate_180(grid)                : 180 度回転
    transpose(grid)                 : 転置
    flip_h(grid) / flip_v(grid)     : 左右反転 / 上下反転
    回転・転置は、行が文字列なら文字列のリスト、そうでなければリストのリストを返す。

    使用例:
"""

DIR4 = ((1, 0), (0, 1), (-1, 0), (0, -1))
DIR8 = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))


def grid_bfs(grid, starts, wall="#", dirs=DIR4):
    h = len(grid)
    w = len(grid[0]) if h else 0
    if starts and isinstance(starts[0], int):
        starts = [starts]
    # 1次元に潰して探索する
    dist = [-1] * (h * w)
    q = deque()
    for i, j in starts:
        if dist[i * w + j] == -1:
            dist[i * w + j] = 0
            q.append(i * w + j)
    while q:
        v = q.popleft()
        i, j = divmod(v, w)
        d = dist[v] + 1
        for di, dj in dirs:
            ni = i + di
            nj = j + dj
            if 0 <= ni < h and 0 <= nj < w:
                u = ni * w + nj
                if dist[u] == -1 and grid[ni][nj] != wall:
                    dist[u] = d
                    q.append(u)
    return [dist[i * w:(i + 1) * w] for i in range(h)]


def grid_find(grid, ch):
    for i, row in enumerate(grid):
        for j, c in enumerate(row):
            if c == ch:
                return i, j
    return None


def grid_find_all(grid, ch):
    return [(i, j) for i, row in enumerate(grid) for j, c in enumerate(row) if c == ch]


def _pack(rows, like):
    if like and isinstance(like[0], str):
        return ["".join(r) for r in rows]
    return [list(r) for r in rows]


def rotate_cw(grid):
    return _pack(zip(*grid[::-1]), grid)


def rotate_ccw(grid):
    return _pack(list(zip(*grid))[::-1], grid)


def rotate_180(grid):
    return _pack([row[::-1] for row in grid[::-1]], grid)


def transpose(grid):
    return _pack(zip(*grid), grid)


def flip_h(grid):
    return _pack([row[::-1] for row in grid], grid)


def flip_v(grid):
    return _pack(grid[::-1], grid)
