import random
from _load import load

SuffixAutomaton = load("string/suffix_automaton").SuffixAutomaton
random.seed(8)

for it in range(1500):
    n = random.randint(0, 25)
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(n))
    if it % 2:
        sam = SuffixAutomaton(s)
    else:
        sam = SuffixAutomaton()
        for c in s:
            sam.extend(c)
    assert len(sam.nxt) <= max(2 * n, 1) + 1
    subs = set(s[i:j] for i in range(n) for j in range(i + 1, n + 1))
    assert sam.count_distinct_substrings() == len(subs)
    od = sam.order()
    assert sorted(od) == list(range(len(sam.nxt)))
    assert all(sam.length[od[i]] <= sam.length[od[i + 1]] for i in range(len(od) - 1))
    for _ in range(20):
        t = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 6)))
        occ = [i for i in range(n - len(t) + 1) if s[i:i + len(t)] == t]
        assert sam.contains(t) == bool(occ)
        assert sam.count_occurrences(t) == len(occ), (s, t)
        assert sam.first_occurrence(t) == (occ[0] if occ else -1)
    t = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 25)))
    best = 0
    for i in range(len(t)):
        for j in range(i + 1, len(t) + 1):
            if t[i:j] in subs:
                best = max(best, j - i)
    l, st = sam.lcs(t)
    assert l == best and (l == 0 or t[st:st + l] in subs)
    # 途中で伸ばしても再計算される
    sam.extend("a")
    s2 = s + "a"
    assert sam.count_occurrences("a") == s2.count("a")
# 整数列
sam = SuffixAutomaton([1, 2, 1, 2, 3])
assert sam.count_occurrences([1, 2]) == 2 and not sam.contains([3, 1])
print("ok")
