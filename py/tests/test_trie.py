import random
from _load import load

Trie = load("string/trie").Trie
random.seed(5)

for it in range(300):
    mode = it % 3
    if mode == 0:
        t = Trie()
        gen = lambda: "".join(random.choice("abc") for _ in range(random.randint(0, 5)))
    elif mode == 1:
        t = Trie(2, ord("0"))
        gen = lambda: "".join(random.choice("01") for _ in range(random.randint(0, 6)))
    else:
        t = Trie(3, 0)
        gen = lambda: [random.randrange(3) for _ in range(random.randint(0, 5))]
    words = []
    for _ in range(100):
        s = gen()
        op = random.randrange(6)
        if op <= 1:
            t.add(s)
            words.append(s)
        elif op == 2:
            ok = t.remove(s)
            assert ok == (s in words)
            if ok:
                words.remove(s)
        elif op == 3:
            assert t.count(s) == words.count(s)
            assert (s in t) == (s in words)
        elif op == 4:
            assert t.count_prefix(s) == sum(1 for w in words if w[:len(s)] == s)
        else:
            assert t.count_prefix_of(s) == sum(1 for w in words if s[:len(w)] == w)
        assert len(t) == len(words)
t = Trie()
v = t.add("abc")
assert t.find("abc") == v and t.find("abd") == -1 and t.find("") == 0
print("ok")
