import random

from _load import load

m = load("ds/meldable_heap")
random.seed(1)

for _ in range(300):
    h = m.MeldableHeap()
    k = random.randint(1, 6)
    roots = [-1] * k
    ref = [[] for _ in range(k)]
    for _ in range(random.randint(0, 120)):
        t = random.randrange(6)
        i = random.randrange(k)
        if t <= 1:
            x = random.randint(-50, 50)
            roots[i] = h.push(roots[i], x)
            ref[i].append(x)
        elif t == 2:
            if ref[i]:
                assert h.top(roots[i]) == min(ref[i])
                roots[i] = h.pop(roots[i])
                ref[i].remove(min(ref[i]))
        elif t == 3:
            j = random.randrange(k)
            if i != j:
                roots[i] = h.meld(roots[i], roots[j])
                roots[j] = -1
                ref[i] += ref[j]
                ref[j] = []
        elif t == 4:
            v = random.randint(-10, 10)
            h.add(roots[i], v)
            ref[i] = [x + v for x in ref[i]]
        else:
            assert sorted(h.items(roots[i])) == sorted(ref[i])
        for j in range(k):
            assert h.empty(roots[j]) == (not ref[j])
            if ref[j]:
                assert h.top(roots[j]) == min(ref[j])
    # 全部取り出すとソート順
    for i in range(k):
        out = []
        r = roots[i]
        while not h.empty(r):
            out.append(h.top(r))
            r = h.pop(r)
        assert out == sorted(ref[i])

# 昇順・降順に大量に入れても落ちない（非再帰）
for seq in (range(200000), range(200000, 0, -1)):
    h = m.MeldableHeap()
    r = -1
    for x in seq:
        r = h.push(r, x)
    h.add(r, 5)
    prev = -1
    cnt = 0
    while r != -1:
        assert h.top(r) > prev
        prev = h.top(r)
        r = h.pop(r)
        cnt += 1
    assert cnt == 200000
print("ok")
