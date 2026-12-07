from collections import defaultdict
from typing import Callable, Hashable, Optional

"""
    桁DP
    ABC 444-B 
    https://atcoder.jp/contests/abc444/submissions/81346921
    桁和がKを求める
    1つの状態だけならラムダ式でよい
    ABC 465-E
    https://atcoder.jp/contests/abc465/submissions/81347176
    複数の状態を持つ桁DP
    trans, acceptは関数で定義する

    注意: leading_zero=False（既定）では、上位のゼロも桁として trans に渡る。
          leading_zero=True にすると先頭のゼロを飛ばす（最初の非ゼロの桁から trans に渡る）。
          count_range は r と l-1 で桁数が変わるので、先頭のゼロで状態が変わる trans のときは
          leading_zero=True を指定すること。
          leading_zero=True のとき、数 0 は trans を一度も通らず accept(init) だけで判定される。
          digit_dp_max は n < 0 のときと受理される数が無いときに None を返す。
"""
def _digits(n: int, base: int, width: Optional[int] = None) -> list[int]:
    # width を指定すると上位を 0 で埋めて width 桁にする
    ds = []
    while n > 0:
        ds.append(n % base)
        n //= base
    if not ds:
        ds.append(0)
    if width is not None and len(ds) < width:
        ds.extend([0] * (width - len(ds)))
    return ds[::-1]

def digit_dp(
        n: int,
        init: Hashable,
        trans: Callable[[Hashable, int], Optional[Hashable]],
        accept: Callable[[Hashable], bool],
        *,
        base: int = 10,
        mod: Optional[int] = None,
        leading_zero: bool = False,
) -> int:
    if n < 0:
        return 0

    # キー: (state, tight, started)
    # tight   : ここまでnの上位桁と一致しているか
    # started : 先頭以外の数字をすでに置いたか
    dp: dict = defaultdict(int)
    dp[(init, True, not leading_zero)] = 1
    for d in _digits(n, base):
        ndp: dict = defaultdict(int)
        for (state, tight, started), cnt in dp.items():
            limit = d if tight else base - 1
            for x in range(limit + 1):
                ntight = tight and x == limit
                if not started and x == 0:
                    key = (state, ntight, False)
                else:
                    ns = trans(state, x)
                    if ns is None:
                        continue
                    key = (ns, ntight, True)
                v = ndp[key] + cnt
                ndp[key] = v % mod if mod else v
        dp = ndp

    ans = 0
    for (state, _, _), cnt in dp.items():
        if accept(state):
            ans += cnt
    return ans % mod if mod else ans

def count_range(
        l: int,
        r: int,
        init: Hashable,
        trans: Callable[[Hashable, int], Optional[Hashable]],
        accept: Callable[[Hashable], bool],
        **kwargs,
) -> int:
    if l > r:
        return 0
    a = digit_dp(r, init, trans, accept, **kwargs)
    b = digit_dp(l-1, init, trans, accept, **kwargs)
    mod = kwargs.get("mod")
    return (a - b) % mod if mod else a - b

NEG = float("-inf")

def digit_dp_max(
        n: int,
        init: Hashable,
        trans: Callable[[Hashable, int, int], Optional[tuple[Hashable, int]]],
        accept: Callable[[Hashable], bool],
        *,
        base: int = 10,
        width: Optional[int] = None,
        leading_zero: bool = False,
) -> Optional[int]:
    if n < 0:
        return None

    ds = _digits(n, base, width)
    L = len(ds)
    dp = {(init, True, not leading_zero): 0}
    for i, d in enumerate(ds):
        pos = L - 1 - i
        ndp = {}
        for (state, tight, started), val in dp.items():
            limit = d if tight else base - 1
            for x in range(limit + 1):
                ntight = tight and x == limit
                if not started and x == 0:
                    key, nv = (state, ntight, False), val
                else:
                    res = trans(state, x, pos)
                    if res is None:
                        continue
                    ns, gain = res
                    key, nv = (ns, ntight, True), val + gain
                if nv > ndp.get(key, NEG):
                    ndp[key] = nv
        dp = ndp

    best = None
    for (state, _, _), val in dp.items():
        if accept(state) and (best is None or val > best):
            best = val
    return best