"""
    提出テンプレート（PyPy 前提）

    ・入力は sys.stdin.readline に差し替える（input() のままだと 10^5 行以上で遅い）
      文字列を読むときは末尾の改行に注意 → input().rstrip() か下の SI() を使う
    ・入力が巨大（10^6 個以上の整数）なら、下の「一括読み込み」のほうが速い
    ・出力は print を何度も呼ばず、リストに溜めて最後に "\n".join でまとめて出す
    ・PyPy は再帰が遅くスタックも浅い。深さが 10^5 を超える DFS は非再帰（スタック）で書くのが安全。
      どうしても再帰で書くときは下の「再帰対策」のコメントを外すか、
      「再帰を非再帰で動かすデコレータ」（bootstrap）を使う
    ・dict / set のキーにタプルを使うと遅い → i * W + j のように整数に潰す
    ・2次元配列は 1次元に潰すと速い（a[i * W + j]）
    ・関数の中に処理を書く（main() に入れる）とグローバル変数アクセスが減って速くなる

    使用例:
"""
import sys

input = sys.stdin.readline

# ---- 再帰対策（再帰 DFS を書くときだけ有効にする） ----
# sys.setrecursionlimit(10 ** 6)
# try:
#     import pypyjit
#     pypyjit.set_param("max_unroll_recursion=-1")
# except ImportError:
#     pass

# ---- 再帰を非再帰で動かすデコレータ（詳しくは misc/bootstrap.py） ----
# 使い方: @bootstrap を付け、再帰呼び出しを (yield f(x))、return v を yield v に書き換える
# from types import GeneratorType
# def bootstrap(f, stack=[]):
#     def wrapped(*args, **kwargs):
#         if stack:
#             return f(*args, **kwargs)
#         to = f(*args, **kwargs)
#         while True:
#             if type(to) is GeneratorType:
#                 stack.append(to)
#                 to = next(to)
#             else:
#                 stack.pop()
#                 if not stack:
#                     break
#                 to = stack[-1].send(to)
#         return to
#     return wrapped

INF = 1 << 60
MOD = 998244353
# MOD = 10 ** 9 + 7


def II():
    """整数1個"""
    return int(input())


def MI():
    """整数を空白区切りで複数個:  a, b = MI()"""
    return map(int, input().split())


def LI():
    """整数のリスト"""
    return list(map(int, input().split()))


def LI1():
    """整数のリスト（1-indexed の入力を 0-indexed に直す）"""
    return [int(x) - 1 for x in input().split()]


def SI():
    """文字列1行（改行を除く）"""
    return input().rstrip()


def LLI(n):
    """n 行の整数リスト"""
    return [list(map(int, input().split())) for _ in range(n)]


def read_graph(n, m, directed=False, weighted=False, base=1):
    """
    m 本の辺を読んで隣接リストを返す。
    weighted=False: g[u] = [v, ...]     weighted=True: g[u] = [(v, w), ...]
    """
    g = [[] for _ in range(n)]
    for _ in range(m):
        if weighted:
            u, v, w = map(int, input().split())
            u -= base
            v -= base
            g[u].append((v, w))
            if not directed:
                g[v].append((u, w))
        else:
            u, v = map(int, input().split())
            u -= base
            v -= base
            g[u].append(v)
            if not directed:
                g[v].append(u)
    return g


# ---- 一括読み込み（入力が巨大なとき） ----
# data = sys.stdin.buffer.read().split()
# it = iter(data)
# n = int(next(it))
# a = [int(next(it)) for _ in range(n)]


def main():
    pass


if __name__ == "__main__":
    main()
