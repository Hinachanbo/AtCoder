"""
    Garsia-Wachs アルゴリズム
    順序付きの重み列が与えられ、「隣り合う2つを併合して1つにする（コスト = 2つの和）」を
    繰り返して1つにするときの総コストの最小値（= 最適な alphabetic binary tree のコスト）。
    区間 DP だと O(N^3)（Knuth で O(N^2)）のところを高速に解く。

    garsia_wachs(a)        : 最小総コスト
    garsia_wachs_depth(a)  : (最小総コスト, 各要素の深さのリスト)
                             深さ = その要素が併合に巻き込まれる回数。総コスト = Σ a[i] * depth[i]

    計算量: list の挿入・削除を使うので最悪 O(N^2) だが、中身は memmove なので
            N = 2*10^5 程度でも十分速い。重みは非負であること。

    使用例:
"""


def garsia_wachs(a):
    w = list(a)
    ans = 0
    i = 0
    while len(w) > 1:
        # w[i] <= w[i+2] となる最小の i を探し、w[i] と w[i+1] を併合する
        if i + 2 >= len(w) or w[i] <= w[i + 2]:
            s = w[i] + w[i + 1]
            ans += s
            del w[i:i + 2]
            # 左側で s 以上の最も右の要素の直後に挿入する
            j = i
            while j > 0 and w[j - 1] < s:
                j -= 1
            w.insert(j, s)
            i = j - 2 if j >= 2 else 0
        else:
            i += 1
    return ans


def garsia_wachs_depth(a):
    n = len(a)
    if n == 0:
        return 0, []
    w = list(a)
    node = list(range(n))   # w と並行して持つ、木の頂点番号
    left = [-1] * n
    right = [-1] * n
    ans = 0
    i = 0
    while len(w) > 1:
        if i + 2 >= len(w) or w[i] <= w[i + 2]:
            s = w[i] + w[i + 1]
            ans += s
            left.append(node[i])
            right.append(node[i + 1])
            v = len(left) - 1
            del w[i:i + 2]
            del node[i:i + 2]
            j = i
            while j > 0 and w[j - 1] < s:
                j -= 1
            w.insert(j, s)
            node.insert(j, v)
            i = j - 2 if j >= 2 else 0
        else:
            i += 1
    # 併合木での各葉の深さ（この木の葉の深さを保ったまま、葉が元の順に並ぶ木が存在する）
    m = len(left)
    depth = [0] * m
    for v in range(m - 1, n - 1, -1):
        depth[left[v]] = depth[v] + 1
        depth[right[v]] = depth[v] + 1
    return ans, depth[:n]
