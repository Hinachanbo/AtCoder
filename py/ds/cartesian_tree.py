def cartesian_tree(a):
    """
    Cartesian Tree  O(N)
    「区間の最小値の位置を根とし、その左側・右側をそれぞれ再帰的に部分木にした」二分木。
    最小値が複数あるときは最も左のものを根にする。
      - 頂点 i の部分木は、a[i] が最小値となる極大な区間に対応する
      - 頂点 l, r の LCA は a[l..r] の最小値の位置
    ヒストグラムの最大長方形や「各要素が最小値になる区間の数え上げ」に使う。

    root, par, left, right = cartesian_tree(a)
      root     : 根（最小値の位置）。a が空なら -1
      par[i]   : 親（根は -1）
      left[i]  : 左の子（無ければ -1）
      right[i] : 右の子（無ければ -1）

    最大値を根にしたいときは cartesian_tree([-v for v in a])

    使用例:
    全部分配列の最小値の総和
    AGC 005-B Minimum Sum https://atcoder.jp/contests/agc005/tasks/agc005_b
    ヒストグラム中の最大長方形
    ABC189-C Mandarin Orange https://atcoder.jp/contests/abc189/submissions/81371676
    その要素を最小値とする最大の区間と区間和
    ABC311-G One More Grid Task https://atcoder.jp/contests/abc311/submissions/81372455
    """
    n = len(a)
    par = [-1] * n
    left = [-1] * n
    right = [-1] * n
    root = -1
    st = []
    for i in range(n):
        v = a[i]
        last = -1
        while st and a[st[-1]] > v:
            last = st.pop()
        if st:
            par[i] = st[-1]
            right[st[-1]] = i
        else:
            root = i
        if last != -1:
            par[last] = i
            left[i] = last
        st.append(i)
    return root, par, left, right


def subtree_ranges(a):
    """
    Cartesian Tree の各頂点の部分木が対応する区間 [lo[i], hi[i]) を返す  O(N)
    = a[i] が最小値となる極大な区間（左は a[i] より真に大きい間、右は a[i] 以上の間だけ伸ばす）

    lo, hi = subtree_ranges(a)
    a[i] が「最も左の最小値」になる区間 [l, r) の個数は (i - lo[i] + 1) * (hi[i] - i)
    """
    n = len(a)
    lo = [0] * n
    hi = [n] * n
    st = []
    for i in range(n):
        v = a[i]
        while st and a[st[-1]] > v:
            hi[st.pop()] = i
        lo[i] = st[-1] + 1 if st else 0
        st.append(i)
    return lo, hi
