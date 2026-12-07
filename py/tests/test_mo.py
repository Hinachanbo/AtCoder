import random
from _load import load

m = load("ds/mo")
random.seed(9)

for case in range(300):
    n = random.randrange(1, 40)
    a = [random.randrange(6) for _ in range(n)]
    q = random.randrange(0, 60)
    mo = m.Mo(n)
    qs = []
    for _ in range(q):
        l = random.randrange(n + 1)
        r = random.randrange(n + 1)
        if l > r:
            l, r = r, l
        mo.add(l, r)
        qs.append((l, r))
    exp = [len(set(a[l:r])) for l, r in qs]

    # 種類数
    cnt = [0] * 6
    state = [0]
    ans = [-1] * q

    def add(i):
        if cnt[a[i]] == 0:
            state[0] += 1
        cnt[a[i]] += 1

    def erase(i):
        cnt[a[i]] -= 1
        if cnt[a[i]] == 0:
            state[0] -= 1

    def out(i):
        ans[i] = state[0]

    mo.run(add, erase, out)
    assert ans == exp

    # 5引数版: 区間を文字列（両端キュー）として持ち、左右の区別を確かめる
    cur = []
    ans2 = [None] * q

    def al(i):
        cur.insert(0, a[i])

    def ar(i):
        cur.append(a[i])

    def el(i):
        assert cur.pop(0) == a[i]

    def er(i):
        assert cur.pop() == a[i]

    def out2(i):
        ans2[i] = cur[:]

    mo.run(al, ar, el, er, out2)
    assert ans2 == [a[l:r] for l, r in qs]
    assert sorted(mo.order()) == list(range(q))
print("ok")
