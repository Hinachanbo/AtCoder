import random
from _load import load

m = load("math/berlekamp_massey")
random.seed(4)


def gen(a, c, n, mod):
    a = [x % mod for x in a]
    d = len(c)
    while len(a) < n:
        a.append(sum(c[j] * a[-1 - j] for j in range(d)) % mod)
    return a[:n]


def satisfies(s, c, mod):
    d = len(c)
    return all((s[i] - sum(c[j] * s[i - 1 - j] for j in range(d))) % mod == 0 for i in range(d, len(s)))


def brute_shortest(s, mod):
    # 小さい mod で最短の長さを全探索
    import itertools
    for d in range(len(s) + 1):
        for c in itertools.product(range(mod), repeat=d):
            if satisfies(s, c, mod):
                return d
    return len(s)


assert m.berlekamp_massey([0, 1, 1, 2, 3, 5, 8, 13]) == [1, 1]
assert m.berlekamp_massey([]) == []
assert m.berlekamp_massey([0, 0, 0]) == []
assert m.berlekamp_massey([5, 5, 5, 5]) == [1]

for mod in (998244353, 10**9 + 7, 5, 2, 3):
    for _ in range(100):
        d = random.choice([1, 2, 3, 5, 8])
        c = [random.randrange(mod) for _ in range(d)]
        a = [random.randrange(mod) for _ in range(d)]
        s = gen(a, c, 2 * d + random.choice([0, 1, 5]), mod)
        r = m.berlekamp_massey(s, mod)
        assert len(r) <= d
        assert satisfies(s, r, mod)
        # 推定した漸化式で先の項も一致する（2d 項以上与えているので）
        far = gen(a, c, 60, mod)
        n = random.randrange(60)
        assert m.guess_nth_term(s, n, mod) == far[n]
        big = random.choice([10**9, 10**18])
        # 巨大な n: 推定した漸化式で行列累乗の代わりに繰り返し二乗…は重いので周期の小さい mod のみ確認
        if mod <= 5 and d <= 3:
            seq = gen(a, c, 2000, mod)
            # 状態は mod^d 通り以下なので周期を見つける
            seen = {}
            i = 0
            while tuple(seq[i:i + d]) not in seen:
                seen[tuple(seq[i:i + d])] = i
                i += 1
            st = seen[tuple(seq[i:i + d])]
            per = i - st
            assert m.guess_nth_term(s, big, mod) == seq[st + (big - st) % per]

# 最短性（小さい mod で全探索と比較）
for mod in (2, 3):
    for _ in range(100):
        s = [random.randrange(mod) for _ in range(random.randrange(1, 8))]
        r = m.berlekamp_massey(s, mod)
        assert satisfies(s, r, mod)
        assert len(r) == brute_shortest(s, mod), (s, r)
print("ok")
