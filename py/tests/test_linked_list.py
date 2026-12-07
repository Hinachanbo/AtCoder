import random

from _load import load

m = load("ds/linked_list")
random.seed(14)

for _ in range(400):
    init = list(range(random.randint(0, 5)))
    random.shuffle(init)
    ll = m.LinkedList(init)
    ref = list(init)
    nxt_key = 100
    for _ in range(40):
        t = random.randrange(8)
        if t == 0:
            ll.append(nxt_key)
            ref.append(nxt_key)
            nxt_key += 1
        elif t == 1:
            ll.appendleft(nxt_key)
            ref.insert(0, nxt_key)
            nxt_key += 1
        elif t == 2 and ref:
            k = random.choice(ref)
            ll.insert_after(k, nxt_key)
            ref.insert(ref.index(k) + 1, nxt_key)
            nxt_key += 1
        elif t == 3 and ref:
            k = random.choice(ref)
            ll.insert_before(k, nxt_key)
            ref.insert(ref.index(k), nxt_key)
            nxt_key += 1
        elif t == 4 and ref:
            k = random.choice(ref)
            ll.remove(k)
            ref.remove(k)
        elif t == 5 and ref:
            k = random.choice(ref)
            i = ref.index(k)
            assert ll.next(k) == (ref[i + 1] if i + 1 < len(ref) else None)
            assert ll.prev(k) == (ref[i - 1] if i > 0 else None)
        elif t == 6 and ref:
            k = random.choice(ref)
            try:
                ll.append(k)
                assert False
            except ValueError:
                pass
        assert list(ll) == ref and len(ll) == len(ref)
        k = random.randint(0, nxt_key)
        assert (k in ll) == (k in ref)
    assert repr(ll) == "LinkedList(%s)" % ref
    assert ll.HEAD not in ll
print("ok")
