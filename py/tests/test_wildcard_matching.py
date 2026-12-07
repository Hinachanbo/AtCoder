import random
from _load import load

m = load("string/wildcard_matching")
random.seed(8)
for it in range(1500):
    n = random.randint(0, 30) if it % 10 else random.randint(100, 300)
    mm = random.randint(0, 8) if it % 10 else random.randint(50, 120)
    k = random.choice([1, 2, 3])
    alpha = "abc"[:k] + "?" * random.choice([0, 1, 3])
    s = "".join(random.choice(alpha) for _ in range(n))
    t = "".join(random.choice(alpha) for _ in range(mm))
    ref = []
    for i in range(n - mm + 1):
        ref.append(all(s[i + j] == t[j] or s[i + j] == "?" or t[j] == "?" for j in range(mm)))
    assert m.wildcard_matching(s, t) == ref
    # リスト・別のワイルドカード
    conv = lambda x: [-1 if c == "?" else ord(c) for c in x]
    assert m.wildcard_matching(conv(s), conv(t), wildcard=-1) == ref
assert m.wildcard_matching("abc", "abcd") == []
assert m.wildcard_matching("abc", "") == [True] * 4
assert m.wildcard_matching("a*c", "abc", "*") == [True]
# パターンが長い場合（巡回畳み込みの経路）
for it in range(200):
    n = random.randint(41, 300)
    k = random.randint(41, n)
    s = "".join(random.choice("ab?") for _ in range(n))
    t = "".join(random.choice("ab?" if it % 2 else "a??") for _ in range(k))
    ref = [all(x == y or x == "?" or y == "?" for x, y in zip(s[i:i + k], t)) for i in range(n - k + 1)]
    assert m.wildcard_matching(s, t) == ref
print("ok")
