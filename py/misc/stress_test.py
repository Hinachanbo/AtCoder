"""
    ストレステスト（解答と愚直解をランダム入力で突き合わせて反例を探す）

    使い方:
      python3 py/misc/stress_test.py 解答.py 愚直.py 生成器.py [オプション]

      生成器.py は「シード（整数）を第1引数に受け取り、入力を標準出力に書く」スクリプト。
      シード s, s+1, ... で入力を作り、解答と愚直解に流して出力を比べる。
      食い違い・実行時エラー・タイムアウトが出た最初のケースで止まり、
      入力と両方の出力を表示して --out のディレクトリに保存する。

    オプション:
      --n 回数        試す回数（既定 1000）
      --seed 開始値   最初のシード（既定 0）
      --timeout 秒    1回の実行の制限時間（既定 10）
      --pypy [パス]   解答を PyPy で実行する。パス省略時は環境変数 PYPY3、無ければ "pypy3"
                      （愚直解と生成器は常にこのスクリプトを動かしている Python で実行）
      --out DIR       反例の保存先（既定 stress_fail）  in.txt / out_sol.txt / out_naive.txt
      --exact         出力を空白区切りのトークン単位ではなく、行末の空白だけ無視して厳密に比較

    終了コード: 反例なし 0、反例あり 1

    出力の比較は既定で「空白・改行で区切ったトークン列が一致するか」。
    答えが複数ありうる問題（構築など）では、愚直.py の代わりに
    「入力と解答の出力を読んで判定する」処理を自分で書く必要がある。

    生成器のテンプレ:
      import random
      import sys

      random.seed(int(sys.argv[1]))
      n = random.randint(1, 8)
      a = [random.randint(1, 10) for _ in range(n)]
      print(n)
      print(*a)

    コツ: 反例は小さいほど調べやすい。まず n も値も小さい範囲で回す。

    使用例:
"""
import argparse
import os
import subprocess
import sys


def run(cmd, data, timeout):
    """(状態, 標準出力, 標準エラー) を返す。状態は "OK" / "RE" / "TLE" """
    try:
        r = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "TLE", "", ""
    if r.returncode != 0:
        return "RE", r.stdout, r.stderr
    return "OK", r.stdout, r.stderr


def same(a, b, exact):
    if exact:
        return [s.rstrip() for s in a.rstrip().split("\n")] == [s.rstrip() for s in b.rstrip().split("\n")]
    return a.split() == b.split()


def clip(s, limit=2000):
    return s if len(s) <= limit else s[:limit] + "\n...（以下省略。全文は保存先のファイルを参照）\n"


def main():
    ap = argparse.ArgumentParser(description="解答と愚直解をランダム入力で突き合わせる")
    ap.add_argument("sol", help="解答")
    ap.add_argument("naive", help="愚直解")
    ap.add_argument("gen", help="入力生成器（第1引数にシード）")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--pypy", nargs="?", const="", default=None)
    ap.add_argument("--out", default="stress_fail")
    ap.add_argument("--exact", action="store_true")
    args = ap.parse_args()

    py = sys.executable
    sol_py = py
    if args.pypy is not None:
        sol_py = args.pypy or os.environ.get("PYPY3") or "pypy3"

    for t in range(args.n):
        seed = args.seed + t
        st, data, err = run([py, args.gen, str(seed)], "", args.timeout)
        if st != "OK":
            print("生成器が失敗しました（seed = %d, %s）" % (seed, st))
            print(clip(err))
            return 2
        st1, out1, err1 = run([sol_py, args.sol], data, args.timeout)
        st2, out2, err2 = run([py, args.naive], data, args.timeout)
        if st2 != "OK":
            reason = "愚直解が %s" % st2
        elif st1 != "OK":
            reason = "解答が %s" % st1
        elif not same(out1, out2, args.exact):
            reason = "出力が不一致 (WA)"
        else:
            if (t + 1) % 100 == 0:
                print("%d ケース一致" % (t + 1), flush=True)
            continue

        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "in.txt"), "w") as f:
            f.write(data)
        with open(os.path.join(args.out, "out_sol.txt"), "w") as f:
            f.write(out1)
        with open(os.path.join(args.out, "out_naive.txt"), "w") as f:
            f.write(out2)
        print("反例を発見: %s（seed = %d, %d ケース目）" % (reason, seed, t + 1))
        print("---- 入力 ----")
        print(clip(data), end="")
        print("---- 解答の出力 ----")
        print(clip(out1), end="")
        if st1 == "RE":
            print("---- 解答の標準エラー ----")
            print(clip(err1), end="")
        print("---- 愚直解の出力 ----")
        print(clip(out2), end="")
        if st2 == "RE":
            print("---- 愚直解の標準エラー ----")
            print(clip(err2), end="")
        print("---- 保存先: %s ----" % os.path.abspath(args.out))
        return 1

    print("%d ケースすべて一致" % args.n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
