# 文字列（py/string）

コード例は、対象ファイルの中身を貼り付けた後にそのまま動く形で書いている（`# ->` は結果）。
文字列を受け取る関数は、特に断りがなければリスト（整数列など）も受け取れる。

| ファイル | ひとこと説明 |
|---|---|
| [aho_corasick.py](#aho_corasickpy--aho-corasick) | 複数パターンの同時検索、オートマトン上の DP |
| [lcp_query.py](#lcp_querypy--任意の2接尾辞の-lcp部分文字列比較) | 任意の2接尾辞の LCP、部分文字列の辞書順比較を O(1) |
| [lyndon.py](#lyndonpy--lyndon-分解最小巡回シフト) | Lyndon 分解、辞書順最小の巡回シフト |
| [manacher.py](#manacherpy--manacher回文半径) | 各中心の最長回文、部分文字列の回文判定 O(1) |
| [palindromic_tree.py](#palindromic_treepy--回文木) | 相異なる回文の列挙・出現回数 |
| [rolling_hash.py](#rolling_hashpy--ローリングハッシュ) | 部分文字列の一致判定 O(1)、LCP |
| [run_length.py](#run_lengthpy--ランレングス圧縮) | 連続する同じ値をまとめる |
| [suffix_array.py](#suffix_arraypy--suffix-arraysa-islcp-配列) | 接尾辞配列・LCP 配列・パターン検索 |
| [suffix_automaton.py](#suffix_automatonpy--suffix-automaton) | 部分文字列の判定・出現回数・最長共通部分文字列 |
| [trie.py](#triepy--trie-木) | 文字列の多重集合、接頭辞の個数 |
| [wildcard_matching.py](#wildcard_matchingpy--ワイルドカードマッチング) | `?` を含むパターンの全位置マッチ |
| [z_algorithm.py](#z_algorithmpy--z-algorithm--kmp) | Z 配列、MP テーブル、文字列検索、最小周期 |

## aho_corasick.py — Aho-Corasick

複数のパターンをまとめてオートマトンにし、テキストを1回なめるだけで全パターンを検索する。
「禁止文字列を含まない文字列の数え上げ」など、オートマトン上の DP にも使う。

| 操作 | 計算量 |
|---|---|
| `add(p)` | O(\|p\|) |
| `build()` | O(Σ\|パターン\| × 文字種) |
| `count(t)` / `count_each(t)` | O(\|t\|)（`count_each` は + 状態数） |
| `find_all(t)` | O(\|t\| + 出現数) |

```python
ac = AhoCorasick()            # 既定は英小文字。整数列なら AhoCorasick(k, 0)
for p in ["he", "she", "hers"]:
    ac.add(p)                 # パターン番号は追加順に 0, 1, 2
ac.build()                    # 追加が終わったら必ず呼ぶ
ac.count("ushers")            # -> 3   全パターンの出現回数の合計
ac.count_each("ushers")       # -> [1, 1, 1]
ac.find_all("ushers")         # -> [(1, 1), (2, 0), (2, 2)]   (開始位置, パターン番号)

# DP 用: ac.size（状態数、根は 0）、ac.nxt[v * 26 + c]（遷移先）、
#        ac.cnt[v]（状態 v で末尾が一致しているパターン数）、ac.fail[v]、ac.order（BFS 順）
```

**注意**
- 空文字列のパターンは追加できない。
- 既定の文字種は英小文字（`char_size=26, base=ord("a")`）。それ以外は文字種数と基準値を渡す。
- `nxt` は状態数 × 文字種の配列を持つ。文字種が大きいとメモリを食う。

## lcp_query.py — 任意の2接尾辞の LCP・部分文字列比較

Suffix Array + LCP 配列 + Sparse Table で、任意の2つの接尾辞の LCP を O(1) で答える。
部分文字列どうしの辞書順比較や、部分文字列の出現回数に使う。SA-IS を内蔵。

| 操作 | 計算量 |
|---|---|
| `LCPQuery(s)` | O(N log N) |
| `lcp` / `lcp_sub` / `compare` / `equal` | O(1) |
| `count(l, r)` / `range(l, r)` | O(log N) |

```python
q = LCPQuery("abracadabra")
q.lcp(0, 7)                # -> 4   s[0:] と s[7:] の最長共通接頭辞（"abra"）
q.lcp_sub(0, 3, 7, 11)     # -> 3   s[0:3] と s[7:11]
q.compare(0, 4, 7, 11)     # -> 0   -1: 前者が小さい / 0: 等しい / 1: 前者が大きい
q.equal(0, 4, 7, 11)       # -> True
q.count(0, 4)              # -> 2   s[0:4] = "abra" の出現回数
q.range(0, 1)              # -> (0, 5)   "a" を接頭辞に持つ接尾辞の sa 上の区間
q.sa                       # -> [10, 7, 0, 3, 5, 8, 1, 4, 6, 9, 2]   q.rank, q.lcp_arr もある
```

**注意**
- 2つの文字列 a, b の間で比べたいときは `a + [区切り] + b` を渡す（区切りはどちらにも現れない値）。
- SA-IS は再帰実装だが深さは O(log N) なので、再帰上限の変更は不要。
- PyPy で N = 5×10^5 の構築が約 0.5 秒。

## lyndon.py — Lyndon 分解・最小巡回シフト

Duval のアルゴリズムによる Lyndon 分解と、辞書順最小（最大）の巡回シフト。
数珠（回転で同一視する列）の正規化に使う。すべて O(N)。

```python
lyndon_factorization("abcab")   # -> [0, 3, 5]   "abc" + "ab"（各語の開始位置 + 末尾に len(s)）
min_rotation("cabab")           # -> 1   s[i:] + s[:i] が辞書順最小になる i
max_rotation("cabab")           # -> 0
canonical_rotation("cabab")     # -> 'ababc'   最小の巡回シフトそのもの
canonical_rotation([3, 1, 2])   # -> [1, 2, 3]
```

**注意**
- 最小が複数あるときは、最も小さい i を返す。
- Lyndon 分解の最後の語の開始位置は、辞書順最小の接尾辞の開始位置と一致する。

## manacher.py — Manacher（回文半径）

各位置を中心とする最長回文を O(N) で求める。部分文字列が回文かどうかを O(1) で判定できる。

```python
manacher_odd("abaaba")   # -> [1, 2, 1, 1, 2, 1]   r[i] = s[i] 中心の奇数長回文の半径（長さ 2r-1）
manacher("abaaba")       # -> [1, 0, 3, 0, 1, 6, 1, 0, 3, 0, 1]
                         #    p[2i] = s[i] 中心の最長回文の長さ、p[2i+1] = s[i] と s[i+1] の間が中心

pal = Palindrome("abaaba")
pal.is_palindrome(0, 6)  # -> True    s[0:6]
pal.is_palindrome(0, 3)  # -> True    "aba"
pal.is_palindrome(1, 4)  # -> False   "baa"
```

**注意**
- `manacher` の戻り値は長さ 2N-1 で、値は「半径」ではなく「回文の長さ」。
- `is_palindrome` は半開区間 `[l, r)`。空と1文字は True。

## palindromic_tree.py — 回文木

文字列の相異なる回文部分文字列を頂点に持つ木（eertree）。
相異なる回文の個数、各回文の出現回数、各位置で終わる回文の個数が求まる。構築 O(N)。

```python
pt = PalindromicTree("abaaba")       # 後から pt.add(c) で1文字ずつ追加もできる
pt.num_distinct()                    # -> 6    相異なる回文の個数
pt.total_palindromes()               # -> 11   回文である部分文字列の総数（位置違いは別に数える）
cnt = pt.count()                     # cnt[v] = 頂点 v の回文の出現回数
[("".join(pt.get(v)), cnt[v]) for v in range(2, pt.size)]
# -> [('a', 4), ('b', 2), ('aba', 2), ('aa', 1), ('baab', 1), ('abaaba', 1)]
pt.depth[pt.suffix_node[5]]          # -> 3    位置 5 で終わる回文の個数（a, aba, abaaba）
pt.add("c")                          # -> True（新しい回文ができた）
```

**注意**
- 頂点 0 は長さ -1 の仮想的な根、頂点 1 は空文字列。実際の回文は頂点 2 以降。
- `pt.get(v)` は文字列を渡した場合も**文字のリスト**を返す。文字列にするには `"".join(...)`。
- 遷移は dict なので文字種は問わない（その分、配列版より定数倍は重い）。
- `pt.length[v]`、`pt.link[v]`（suffix link）、`pt.end_pos[v]` も参照できる。

## rolling_hash.py — ローリングハッシュ

部分文字列のハッシュを O(1) で取り出し、一致判定や LCP を行う。mod 2^61-1、基数は実行ごとの乱数。

| 操作 | 計算量 |
|---|---|
| `RollingHash(s)` | O(N) |
| `get(l, r)` / `all()` / `concat` | O(1) |
| `lcp(i, j)` | O(log N) |

```python
rh = RollingHash("abcabc")           # 非負整数のリストも可
rh.get(0, 3) == rh.get(3, 6)         # -> True    s[0:3] と s[3:6]
rh.get(0, 3) == rh.get(1, 4)         # -> False
rh.lcp(0, 3)                         # -> 3       s[0:] と s[3:] の LCP

rh2 = RollingHash("xabcx")           # 別の文字列とも比較できる（基数を共有している）
rh.get(0, 3) == rh2.get(1, 4)        # -> True
rh.lcp(3, 1, rh2)                    # -> 3       s[3:] と "xabcx"[1:] の LCP

# 連結: h1 の後ろに「ハッシュ h2・長さ len2」の文字列を繋げたハッシュ
RollingHash.concat(rh.get(0, 2), rh.get(2, 6), 4) == rh.all()   # -> True
RollingHash.hash_of("abc") == rh.get(0, 3)                      # -> True（テーブルを作らない）
```

**注意**
- ハッシュ値そのものは実行ごとに変わる（基数が乱数）。値を直接出力・保存しない。
- 回文判定は、反転した文字列の `RollingHash` を別に作って比較する。
- 衝突確率は 1 回の比較あたり約 N / 2^61。実用上は無視できる。

## run_length.py — ランレングス圧縮

連続する同じ値をまとめる。O(N)。

```python
rle("aaabcc")                  # -> [('a', 3), ('b', 1), ('c', 2)]
"".join(rle_decode(rle("aaabcc")))   # -> 'aaabcc'（rle_decode はリストを返す）
rle_ranges("aaabcc")           # -> [('a', 0, 3), ('b', 3, 4), ('c', 4, 6)]   半開区間 [l, r)
rle([1, 1, 2])                 # -> [(1, 2), (2, 1)]
```

## suffix_array.py — Suffix Array（SA-IS）・LCP 配列

接尾辞を辞書順に並べた配列と、隣り合う接尾辞の LCP。相異なる部分文字列の数え上げやパターン検索に使う。

| 関数 | 計算量 |
|---|---|
| `suffix_array(s)` / `lcp_array(s, sa)` | O(N) |
| `count_distinct_substrings(s)` | O(N) |
| `sa_search(s, sa, p)` | O(\|p\| log N) |

```python
s = "abracadabra"
sa = suffix_array(s)             # -> [10, 7, 0, 3, 5, 8, 1, 4, 6, 9, 2]
lcp_array(s, sa)                 # -> [1, 4, 1, 1, 0, 3, 0, 0, 0, 2]   長さ N-1
count_distinct_substrings(s)     # -> 54
lo, hi = sa_search(s, sa, "abra")    # -> (1, 3)
hi - lo                          # -> 2          出現回数
sorted(sa[lo:hi])                # -> [0, 7]     出現位置
```

**注意**
- `lcp[i]` は `s[sa[i]:]` と `s[sa[i+1]:]` の LCP。任意の2接尾辞の LCP が要るなら `lcp_query.py` を使う。
- SA-IS は再帰実装だが深さは O(log N) なので、再帰上限の変更は不要。
- PyPy で N = 5×10^5 の SA + LCP が約 0.5 秒。

## suffix_automaton.py — Suffix Automaton

文字列 s の全ての部分文字列を受理する最小のオートマトン。構築 O(N)。
部分文字列かどうかの判定、出現回数、別の文字列との最長共通部分文字列に使う。

```python
sam = SuffixAutomaton("abracadabra")   # sam.extend(c) で1文字ずつ追加もできる
sam.contains("cad")                    # -> True
sam.contains("cab")                    # -> False
sam.count_distinct_substrings()        # -> 54
sam.count_occurrences("abra")          # -> 2（無ければ 0）
sam.first_occurrence("cad")            # -> 4（無ければ -1）
sam.lcs("xxcadabyy")                   # -> (5, 2)   (長さ, 引数側での開始位置)  "cadab"
```

**注意**
- 遷移は dict。文字種を問わない代わりに定数倍は重め（英小文字だけなら Suffix Array の方が速いことが多い）。
- `count_occurrences` は初回だけ O(状態数) の前計算が走る。
- 内部は `sam.nxt[v]`（遷移 dict）、`sam.link[v]`、`sam.length[v]`、`sam.order()`（トポロジカル順）。状態数は最大 2N。

## trie.py — Trie 木

文字列の多重集合を配列ベースの Trie で管理する。各操作 O(|s|)。

```python
t = Trie()                    # 既定は英小文字。Trie(2, ord("0")) で "0"/"1"、Trie(k, 0) で整数列
for w in ["apple", "app", "apt", "app"]:
    t.add(w)                  # 末端の頂点番号を返す
t.count("app")                # -> 2   一致する文字列の個数
t.count_prefix("ap")          # -> 4   "ap" を接頭辞に持つ文字列の個数
t.count_prefix_of("apple")    # -> 3   "apple" の接頭辞になっている文字列の個数（app, app, apple）
"apt" in t, "ap" in t         # -> (True, False)
len(t)                        # -> 4
t.remove("app")               # -> True（1個削除。無ければ False）
t.count("app")                # -> 1
```

**注意**
- 既定の文字種は英小文字（`char_size=26, base=ord("a")`）。範囲外の文字を入れると、`IndexError` になるか別の頂点に書き込んで壊れる。
- 削除しても頂点は残る（`t.find(s)` は削除済みの頂点も辿れる）。
- Trie 上の DP は `t.nxt[v * char_size + c]`（子、無ければ -1）、`t.cnt[v]`、`t.end[v]` を直接触る。根は 0。

## wildcard_matching.py — ワイルドカードマッチング

「任意の1文字と一致するワイルドカード」を含むパターンを、テキストの全位置について判定する。
テキスト側・パターン側のどちらにワイルドカードがあってもよい。NTT を内蔵。O((N + M) log(N + M))。

```python
wildcard_matching("abcabxab", "ab?")
# -> [True, False, False, True, False, False]   res[i] = s[i:i+M] と t が一致するか
wildcard_matching("a?c", "?b")                  # -> [True, False]
wildcard_matching([1, 2, 0, 2], [0, 2], wildcard=0)   # -> [True, True, True]   整数列（0 がワイルドカード）
```

**注意**
- 戻り値の長さは N - M + 1。N < M なら空リスト。
- 文字に乱数を割り当てる乱択（mod 998244353）。誤判定確率は約 N / 10^9 で、ごく低確率で誤って True になり得る。
- PyPy で N = 5×10^5、M = 2×10^5 が約 0.3〜0.5 秒。

## z_algorithm.py — Z algorithm / KMP

接頭辞との一致長（Z 配列）、MP テーブル、文字列検索、最小周期。すべて O(N)。

```python
z_algorithm("aabaaab")           # -> [7, 1, 0, 2, 3, 1, 0]   z[i] = s と s[i:] の LCP（z[0] = N）
mp_table("aabaa")                # -> [-1, 0, 1, 0, 1, 2]     b[i] = s[:i] の最長 border（長さ N+1）
kmp_search("abababa", "aba")     # -> [0, 2, 4]   出現開始位置
z_search("abababa", "aba")       # -> [0, 2, 4]   同じ結果（Z algorithm 版）
min_period("abcabcab")           # -> 3   s[i] == s[i+p] が全 i で成り立つ最小の p
```

**注意**
- `mp_table` は `b[0] = -1` で長さ N+1。
- `z_search` は t と p を `+` で連結するので、両方とも同じ型（文字列どうし・リストどうし）であること。
- `min_period` の結果 p が N を割り切るとは限らない（上の例は 8 文字で周期 3）。
