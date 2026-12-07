import random
from _load import load

g = load("misc/grid")
random.seed(15)

for it in range(1500):
    h = random.randint(1, 6)
    w = random.randint(1, 6)
    grid = ["".join(random.choice("..#") for _ in range(w)) for _ in range(h)]
    if it % 2:
        grid2 = [list(r) for r in grid]
    else:
        grid2 = grid
    dirs = random.choice([g.DIR4, g.DIR8])
    assert len(set(g.DIR4)) == 4 and len(set(g.DIR8)) == 8
    free = [(i, j) for i in range(h) for j in range(w) if grid[i][j] == "."]
    if free:
        starts = random.sample(free, random.randint(1, min(3, len(free))))
        INF = 10 ** 9
        dist = [[INF] * w for _ in range(h)]
        for i, j in starts:
            dist[i][j] = 0
        # Bellman-Ford 的に緩和
        ch = True
        while ch:
            ch = False
            for i in range(h):
                for j in range(w):
                    if dist[i][j] == INF:
                        continue
                    for di, dj in dirs:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < h and 0 <= nj < w and grid[ni][nj] != "#" and dist[ni][nj] > dist[i][j] + 1:
                            dist[ni][nj] = dist[i][j] + 1
                            ch = True
        exp = [[-1 if x == INF else x for x in row] for row in dist]
        assert g.grid_bfs(grid2, starts, dirs=dirs) == exp
        if len(starts) == 1:
            assert g.grid_bfs(grid2, starts[0], dirs=dirs) == exp
    # 回転など
    cw = g.rotate_cw(grid2)
    assert len(cw) == w and len(cw[0]) == h
    for i in range(h):
        for j in range(w):
            assert cw[j][h - 1 - i] == grid[i][j]
            assert g.rotate_ccw(grid2)[w - 1 - j][i] == grid[i][j]
            assert g.rotate_180(grid2)[h - 1 - i][w - 1 - j] == grid[i][j]
            assert g.transpose(grid2)[j][i] == grid[i][j]
            assert g.flip_h(grid2)[i][w - 1 - j] == grid[i][j]
            assert g.flip_v(grid2)[h - 1 - i][j] == grid[i][j]
    assert isinstance(cw[0], str) == isinstance(grid2[0], str)
    assert g.rotate_ccw(cw) == grid2 and g.rotate_cw(g.rotate_cw(grid2)) == g.rotate_180(grid2)
    assert g.grid_find_all(grid2, "#") == [(i, j) for i in range(h) for j in range(w) if grid[i][j] == "#"]
    f = g.grid_find(grid2, "#")
    allp = g.grid_find_all(grid2, "#")
    assert f == (allp[0] if allp else None)
print("ok")
