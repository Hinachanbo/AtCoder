import random
from _load import load

m = load("string/palindromic_tree")
random.seed(6)
for it in range(1500):
    n = random.randint(0, 25)
    k = random.choice([1, 2, 3, 26])
    s = "".join(random.choice("abcdefghijklmnopqrstuvwxyz"[:k]) for _ in range(n))
    pt = m.PalindromicTree(s if it % 2 else list(s))
    occ = {}
    for i in range(n):
        for j in range(i + 1, n + 1):
            t = s[i:j]
            if t == t[::-1]:
                occ[t] = occ.get(t, 0) + 1
    assert pt.num_distinct() == len(occ) == pt.size - 2
    assert pt.total_palindromes() == sum(occ.values())
    cnt = pt.count()
    seen = set()
    for v in range(2, pt.size):
        t = "".join(pt.get(v))
        assert t == t[::-1] and len(t) == pt.length[v] and t not in seen
        seen.add(t)
        assert cnt[v] == occ[t]
        # suffix link = 最長の真の回文接尾辞
        best = 0
        for ln in range(len(t) - 1, 0, -1):
            u = t[len(t) - ln:]
            if u == u[::-1]:
                best = ln
                break
        assert pt.length[pt.link[v]] == best
        assert pt.depth[v] == sum(1 for ln in range(1, len(t) + 1) if t[len(t) - ln:] == t[len(t) - ln:][::-1])
    for i in range(n):
        v = pt.suffix_node[i]
        ln = max(L for L in range(1, i + 2) if s[i + 1 - L:i + 1] == s[i + 1 - L:i + 1][::-1])
        assert pt.length[v] == ln
        assert pt.depth[v] == sum(1 for L in range(1, i + 2) if s[i + 1 - L:i + 1] == s[i + 1 - L:i + 1][::-1])
pt = m.PalindromicTree()
assert [pt.add(c) for c in "abaab"] == [True, True, True, True, True] and pt.add("a") and not pt.add("a") is None
pt = m.PalindromicTree("a" * 200000)
assert pt.num_distinct() == 200000 and pt.count()[2] == 200000
print("ok")
