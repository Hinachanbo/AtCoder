import random
from _load import load

AhoCorasick = load("string/aho_corasick").AhoCorasick
random.seed(6)

for it in range(1500):
    k = random.randint(1, 3)
    if it % 2 == 0:
        ac = AhoCorasick()
        gen = lambda lo, hi: "".join(random.choice("abc"[:k]) for _ in range(random.randint(lo, hi)))
    else:
        ac = AhoCorasick(k, 0)
        gen = lambda lo, hi: [random.randrange(k) for _ in range(random.randint(lo, hi))]
    pats = [gen(1, 5) for _ in range(random.randint(1, 8))]
    for i, p in enumerate(pats):
        assert ac.add(p) == i
    ac.build()
    for _ in range(5):
        t = gen(0, 30)
        occ = []
        for e in range(1, len(t) + 1):
            for i, p in enumerate(pats):
                if e >= len(p) and t[e - len(p):e] == p:
                    occ.append((e, e - len(p), i))
        each = [0] * len(pats)
        for _, _, i in occ:
            each[i] += 1
        assert ac.count(t) == len(occ)
        assert ac.count_each(t) == each
        got = ac.find_all(t)
        assert sorted(got) == sorted((s, i) for _, s, i in occ)
        # 終了位置の昇順
        ends = [s + len(pats[i]) for s, i in got]
        assert ends == sorted(ends)
    # 遷移表が全て埋まっている・fail の定義
    for v in range(ac.size):
        for c in range(k):
            assert 0 <= ac.move(v, c) < ac.size
print("ok")
