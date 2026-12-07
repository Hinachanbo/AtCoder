from types import GeneratorType


_STACK = []


def bootstrap(f):
    """
    再帰関数を非再帰で実行するデコレータ（ジェネレータ方式）
    再帰のまま書いた DFS / 木DP / メモ化再帰を、スタックオーバーフローさせずに動かす。
    深さ 10^6 でも落ちない。速度は素の再帰より少し遅い程度。

    書き換え方（3か所だけ）:
      1. 関数に @bootstrap を付ける
      2. 再帰呼び出し   f(x)        →  (yield f(x))        戻り値を使わないときも yield f(x)
      3. return 値      return v    →  yield v             値を返さないときも最後に yield（None）が必要

    例: 部分木サイズを求める木DP
      @bootstrap
      def dfs(v, p):
          res = 1
          for c in g[v]:
              if c != p:
                  res += yield dfs(c, v)
          size[v] = res
          yield res

      dfs(0, -1)

    注意:
      ・どの経路でも、関数を抜ける前に必ず「yield 値」を1回実行すること（yield せずに終わるとエラー）
        途中で抜けたいときは  yield v  の直後に  return  を置く
      ・戻り値としてジェネレータそのものは返せない
      ・@bootstrap を付けた関数どうしの相互再帰も可（スタックは全関数で共有している）
        ただし @bootstrap 付き関数の中から別の @bootstrap 付き関数を呼ぶときも必ず yield を付けること

    使用例:
    """
    stack = _STACK

    def wrapped(*args, **kwargs):
        if stack:
            # 再帰の内側から呼ばれた: ジェネレータを作って返すだけ（実行は外側のループが行う）
            return f(*args, **kwargs)
        to = f(*args, **kwargs)
        try:
            while True:
                if type(to) is GeneratorType:
                    stack.append(to)
                    to = next(to)
                else:
                    stack.pop()
                    if not stack:
                        break
                    to = stack[-1].send(to)
        finally:
            # 途中で例外が出ても次の呼び出しが壊れないようにする
            del stack[:]
        return to

    return wrapped
