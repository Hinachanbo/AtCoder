import random
import sys

from _load import load

m = load("misc/bootstrap")
bootstrap = m.bootstrap
random.seed(1)

# 部分木サイズ・高さを愚直（親をたどる）と比較
for _ in range(300):
    n = random.randint(1, 30)
    par = [-1] + [random.randrange(i) for i in range(1, n)]
    g = [[] for _ in range(n)]
    for i in range(1, n):
        g[par[i]].append(i)
        g[i].append(par[i])
    size = [0] * n

    @bootstrap
    def dfs(v, p):
        res = 1
        for c in g[v]:
            if c != p:
                res += yield dfs(c, v)
        size[v] = res
        yield res

    assert dfs(0, -1) == n
    exp = [1] * n
    for i in range(n - 1, 0, -1):
        exp[par[i]] += exp[i]
    assert size == exp

    @bootstrap
    def height(v, p):
        h = 0
        for c in g[v]:
            if c != p:
                h = max(h, (yield height(c, v)) + 1)
        yield h

    dep = [0] * n
    for i in range(1, n):
        dep[i] = dep[par[i]] + 1
    assert height(0, -1) == max(dep)

# メモ化再帰・早期 return・戻り値なし・キーワード引数
memo = {}


@bootstrap
def fib(k):
    if k < 2:
        yield k
        return
    if k not in memo:
        memo[k] = (yield fib(k - 1)) + (yield fib(k - 2))
    yield memo[k]


a, b = 0, 1
for _ in range(5000):
    a, b = b, a + b
assert fib(5000) == a
assert fib(3) == 2

seen = []


@bootstrap
def walk(k, step=1):
    seen.append(k)
    if k > 0:
        yield walk(k - step, step=step)
    yield


assert walk(10, step=2) is None
assert seen == [10, 8, 6, 4, 2, 0]


# 相互再帰
@bootstrap
def even(k):
    if k == 0:
        yield True
    else:
        yield (yield odd(k - 1))


@bootstrap
def odd(k):
    if k == 0:
        yield False
    else:
        yield (yield even(k - 1))


assert even(10001) is False and odd(10001) is True and even(20000) is True


# 例外が出たあとも使える
@bootstrap
def boom(k):
    if k == 0:
        raise ValueError
    yield (yield boom(k - 1))


try:
    boom(5)
    assert False
except ValueError:
    pass
assert fib(10) == 55

# 深さ 10^6 でも落ちない（再帰上限は既定のまま）
N = 10 ** 6
assert sys.getrecursionlimit() < N


@bootstrap
def deep(k):
    if k == 0:
        yield 0
    else:
        yield (yield deep(k - 1)) + 1


assert deep(N) == N
print("ok")
