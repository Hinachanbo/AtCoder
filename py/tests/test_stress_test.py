import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
script = os.path.join(os.path.dirname(here), "misc", "stress_test.py")

GEN = """import random, sys
random.seed(int(sys.argv[1]))
n = random.randint(1, 6)
print(n)
print(*[random.randint(-5, 5) for _ in range(n)])
"""
NAIVE = """n = int(input())
a = list(map(int, input().split()))
print(max(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1)))
"""
GOOD = """n = int(input())
a = list(map(int, input().split()))
best = cur = a[0]
for x in a[1:]:
    cur = max(cur + x, x)
    best = max(best, cur)
print(best, " ")
"""
# 全部負のときに 0 を出してしまうバグ
BAD = """n = int(input())
a = list(map(int, input().split()))
best = cur = 0
for x in a:
    cur = max(cur + x, 0)
    best = max(best, cur)
print(best)
"""
# n == 3 のときだけ実行時エラー
RE = NAIVE.replace("a = list", "x = 1 // (n - 3)\na = list")
# n == 2 のときだけ無限ループ
TLE = NAIVE.replace("a = list", "while n == 2:\n    pass\na = list")

with tempfile.TemporaryDirectory() as d:
    def w(name, src):
        p = os.path.join(d, name)
        with open(p, "w") as f:
            f.write(src)
        return p

    gen = w("gen.py", GEN)
    naive = w("naive.py", NAIVE)
    out = os.path.join(d, "fail")

    def run(sol, *opts):
        return subprocess.run([sys.executable, script, sol, naive, gen, "--out", out] + list(opts),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)

    r = run(w("good.py", GOOD), "--n", "12")
    assert r.returncode == 0 and "12 ケースすべて一致" in r.stdout, r.stdout + r.stderr
    assert not os.path.exists(out)

    r = run(w("bad.py", BAD), "--n", "200")
    assert r.returncode == 1 and "WA" in r.stdout, r.stdout + r.stderr
    # 保存された入力が本当に反例であること
    with open(os.path.join(out, "in.txt")) as f:
        data = f.read()
    a = list(map(int, data.split()))[1:]
    assert max(a) < 0
    with open(os.path.join(out, "out_sol.txt")) as f:
        assert f.read().split() == ["0"]
    with open(os.path.join(out, "out_naive.txt")) as f:
        assert f.read().split() == [str(max(a))]

    r = run(w("re.py", RE), "--n", "200")
    assert r.returncode == 1 and "解答が RE" in r.stdout and "ZeroDivisionError" in r.stdout, r.stdout + r.stderr
    with open(os.path.join(out, "in.txt")) as f:
        assert f.read().split()[0] == "3"

    r = run(w("tle.py", TLE), "--n", "200", "--timeout", "0.5")
    assert r.returncode == 1 and "解答が TLE" in r.stdout, r.stdout + r.stderr
    with open(os.path.join(out, "in.txt")) as f:
        assert f.read().split()[0] == "2"

    # --exact では空白の違いは行末のみ無視
    r = run(w("good2.py", GOOD), "--n", "6", "--exact", "--seed", "100")
    assert r.returncode == 0, r.stdout + r.stderr

    # --pypy にパスを渡す（ここでは同じ処理系を渡して経路だけ確認）
    r = run(w("good3.py", GOOD), "--n", "3", "--pypy", sys.executable)
    assert r.returncode == 0, r.stdout + r.stderr
print("ok")
