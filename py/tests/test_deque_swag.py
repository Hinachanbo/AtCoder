import random
from collections import deque

from _load import load

m = load("ds/deque_swag")
random.seed(1)

# 非可換な演算: 1次関数の合成 (a, b) = ax + b を mod で。左から順に適用
MOD = 1000003
op = lambda f, g: (f[0] * g[0] % MOD, (f[1] * g[0] + g[1]) % MOD)
e = (1, 0)

for it in range(500):
    dq = m.DequeSWAG(op, e)
    ref = deque()
    # 偏りを変えて分け直しを色々起こす
    w = random.choice([[1, 1, 1, 1], [3, 1, 1, 3], [1, 3, 3, 1], [3, 3, 1, 1], [1, 4, 0, 2]])
    for _ in range(random.randint(0, 80)):
        t = random.choices(range(4), w)[0]
        if t == 0:
            x = (random.randrange(MOD), random.randrange(MOD))
            dq.append(x)
            ref.append(x)
        elif t == 1:
            x = (random.randrange(MOD), random.randrange(MOD))
            dq.appendleft(x)
            ref.appendleft(x)
        elif t == 2:
            if ref:
                assert dq.pop() == ref.pop()
            else:
                try:
                    dq.pop()
                    assert False
                except IndexError:
                    pass
        else:
            if ref:
                assert dq.popleft() == ref.popleft()
            else:
                try:
                    dq.popleft()
                    assert False
                except IndexError:
                    pass
        assert len(dq) == len(ref)
        acc = e
        for x in ref:
            acc = op(acc, x)
        assert dq.prod() == acc
        if ref:
            i = random.randrange(len(ref))
            assert dq[i] == ref[i] and dq[-1] == ref[-1] and dq[0] == ref[0]

# min
dq = m.DequeSWAG(min, 10 ** 18)
ref = deque()
for _ in range(5000):
    t = random.randrange(5)
    if t <= 1:
        x = random.randrange(1000)
        if t:
            dq.append(x)
            ref.append(x)
        else:
            dq.appendleft(x)
            ref.appendleft(x)
    elif ref:
        if t == 2:
            assert dq.pop() == ref.pop()
        else:
            assert dq.popleft() == ref.popleft()
    assert dq.prod() == (min(ref) if ref else 10 ** 18)
print("ok")
