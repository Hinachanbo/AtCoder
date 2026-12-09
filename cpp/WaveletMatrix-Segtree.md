# Wavelet matrix of Segtree
## 概要
2次元平面上にある点が事前に与えられている時、オンラインでいろいろなクエリを処理する  
Wavelet Matrixとセグメント木を組み合わせることで、区間に対する条件付きの集約や検索を効率的に行
## 使い方
update(int idx, T val) : セグ木の位置idxの値をvalに更新する  
query(int r, T upper) : 区間[0,r)の要素のうち値が[0,upper)に属するものに対して、セグ木上の値を集約して返す
## コード 
```cpp
// Wavelet Matrixに乗せるセグ木（現在は最大値）
const ll INF = 1e18;
using S = ll;
S op(S a, S b) { return max(a,b); };
S e() { return -INF; };


struct SuccinctIndexableDictionary {
  unsigned long long length;
  unsigned long long blocks;
  vector<unsigned> bit, sum;

  SuccinctIndexableDictionary() = default;

  SuccinctIndexableDictionary(unsigned long long length)
      : length(length), blocks((length + 31) >> 5) {
    bit.assign(blocks, 0U);
    sum.assign(blocks, 0U);
  }

  void set(int k) { bit[k >> 5] |= 1U << (k & 31); }

  void build() {
    sum[0] = 0U;
    for (unsigned long long i = 1; i < blocks; i++) {
      sum[i] = sum[i - 1] + __builtin_popcount(bit[i - 1]);
    }
  }

  bool operator[](int k) { return (bool((bit[k >> 5] >> (k & 31)) & 1)); }

  int rank(int k) {
    return (sum[k >> 5] +
            __builtin_popcount(bit[k >> 5] & ((1U << (k & 31)) - 1)));
  }

  int rank(bool val, int k) { return (val ? rank(k) : k - rank(k)); }
};

// WaveletMatrix
template <typename T, int MAXLOG>
struct WaveletMatrix {
  unsigned long long length;
  SuccinctIndexableDictionary matrix[MAXLOG];
  int mid[MAXLOG];
  vector<int> pos[MAXLOG];
  segtree<S,op,e> seg[MAXLOG];

  WaveletMatrix() = default;

  WaveletMatrix(vector<T> v) : length(v.size()) {
    vector<T> l(length), r(length);
    vector<ll> ord(length), l_ord(length), r_ord(length);
    iota(ALL(ord),0);
    for (int level = MAXLOG - 1; level >= 0; level--) {
      matrix[level] = SuccinctIndexableDictionary(length + 1);
      seg[level] = segtree<S,op,e>(length);
      int left = 0, right = 0;
      for (unsigned long long i = 0; i < length; i++) {
        if (((v[i] >> level) & 1)) {
          matrix[level].set(i);
          r[right] = v[i];
          r_ord[right] = ord[i];
          right++;
        } else {
          l[left] = v[i];
          l_ord[left] = ord[i];
          left++;
        }
      }
      mid[level] = left;
      matrix[level].build();
      v.swap(l);
      ord.swap(l_ord);
      for (int i = 0; i < right; i++) {
        v[left + i] = r[i];
        ord[left + i] = r_ord[i];
      }
      pos[level].resize(length);
      for (int i = 0; i < length; i++) {
        pos[level][ord[i]] = i;
      }
    }
  }

  void update(int idx, T val) {
    for(int level=MAXLOG-1; level >= 0; level--) {
        seg[level].set(pos[level][idx], val);
    }
  }

  pair<int, int> succ(bool f, int l, int r, int level) {
    return {matrix[level].rank(f, l) + mid[level] * f,
            matrix[level].rank(f, r) + mid[level] * f};
  }

  T access(int k) {
    T ret = 0;
    for (int level = MAXLOG - 1; level >= 0; level--) {
      bool f = matrix[level][k];
      if (f) ret |= T(1) << level;
      k = matrix[level].rank(f, k) + mid[level] * f;
    }
    return ret;
  }

  T operator[](const int &k) { return access(k); }

  int rank(const T &x, int r) {
    int l = 0;
    for (int level = MAXLOG - 1; level >= 0; level--) {
      tie(l, r) = succ((x >> level) & 1, l, r, level);
    }
    return r - l;
  }

  T kth_smallest(int l, int r, int k) {
    assert(0 <= k && k < r - l);
    T ret = 0;
    for (int level = MAXLOG - 1; level >= 0; level--) {
      int cnt = matrix[level].rank(false, r) - matrix[level].rank(false, l);
      bool f = cnt <= k;
      if (f) {
        ret |= T(1) << level;
        k -= cnt;
      }
      tie(l, r) = succ(f, l, r, level);
    }
    return ret;
  }

  T kth_largest(int l, int r, int k) {
    return kth_smallest(l, r, r - l - k - 1);
  }

  int range_freq(int l, int r, T upper) {
    int ret = 0;
    for (int level = MAXLOG - 1; level >= 0; level--) {
      bool f = ((upper >> level) & 1);
      if (f) ret += matrix[level].rank(false, r) - matrix[level].rank(false, l);
      tie(l, r) = succ(f, l, r, level);
    }
    return ret;
  }

  ll query(int r, T upper) {
    ll ret = -INF;
    ll l = 0;
    for (int level = MAXLOG - 1; level >= 0; level--) {
      bool f = ((upper >> level) & 1);
      ll l0 = matrix[level].rank(false, l);
      ll r0 = matrix[level].rank(false, r);
      if (f) {
        chmax(ret, seg[level].prod(l0,r0));
        l = matrix[level].rank(true,l)+mid[level];
        r = matrix[level].rank(true,r)+mid[level];
      }else{
        l=l0;
        r=r0;
      }
    }
    // chmax(ret, seg[0].prod(l,r)); // value==upper
    return ret;
  }

  int range_freq(int l, int r, T lower, T upper) {
    return range_freq(l, r, upper) - range_freq(l, r, lower);
  }

  T prev_value(int l, int r, T upper) {
    int cnt = range_freq(l, r, upper);
    return cnt == 0 ? T(-1) : kth_smallest(l, r, cnt - 1);
  }

  T next_value(int l, int r, T lower) {
    int cnt = range_freq(l, r, lower);
    return cnt == r - l ? T(-1) : kth_smallest(l, r, cnt);
  }
};

template <typename T, int MAXLOG>
struct CompressedWaveletMatrix {
  WaveletMatrix<int, MAXLOG> mat;
  vector<T> ys;

  CompressedWaveletMatrix(const vector<T> &v) : ys(v) {
    sort(begin(ys), end(ys));
    ys.erase(unique(begin(ys), end(ys)), end(ys));
    vector<int> t(v.size());
    for (int i = 0; i < v.size(); i++) t[i] = get(v[i]);
    mat = WaveletMatrix<int, MAXLOG>(t);
  }

  inline int get(const T &x) {
    return lower_bound(begin(ys), end(ys), x) - begin(ys);
  }

  T access(int k) { return ys[mat.access(k)]; }

  T operator[](const int &k) { return access(k); }

  int rank(const T &x, int r) {
    auto pos = get(x);
    if (pos == ys.size() || ys[pos] != x) return 0;
    return mat.rank(pos, r);
  }

  T kth_smallest(int l, int r, int k) { return ys[mat.kth_smallest(l, r, k)]; }

  T kth_largest(int l, int r, int k) { return ys[mat.kth_largest(l, r, k)]; }

  int range_freq(int l, int r, T upper) {
    return mat.range_freq(l, r, get(upper));
  }

  int range_freq(int l, int r, T lower, T upper) {
    return mat.range_freq(l, r, get(lower), get(upper));
  }

  T prev_value(int l, int r, T upper) {
    auto ret = mat.prev_value(l, r, get(upper));
    return ret == -1 ? T(-1) : ys[ret];
  }

  T next_value(int l, int r, T lower) {
    auto ret = mat.next_value(l, r, get(lower));
    return ret == -1 ? T(-1) : ys[ret];
  }

  void update(int idx, ll val) {
    mat.update(idx, val);
  }

  ll query(int r, const T& upper) {
    return mat.query(r, get(upper));
  }
};
```