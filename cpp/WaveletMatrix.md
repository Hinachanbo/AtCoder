# Wavelet matrix
## 概要
https://ei1333.github.io/library/structure/wavelet/wavelet-matrix.hpp  
2次元平面上にある点が事前に与えられている時、オンラインでいろいろなクエリを処理する  
## 使い方
WaveletMatrix<T,64> (v) : 各要素の高さ v を初期値として構築する.  
CompressedWaveletMatrix<T,64> (v) : 各要素の高さ v を座標圧縮したものを初期値として構築する.
access(k) : k番目の要素を返す.  
rank(x, r) : 区間 [0,r)に含まれる x の個数を返す.  
kth_smallest(l, r, k) : 区間[l,r)の要素のうち k番目(0-indexed) に小さいものを返す.  
kth_largest(l, r, k) : 区間[l,r)の要素のうちk番目 (0-indexed) に大きいものを返す.  
range_freq(l, r, lower, upper) : 区間[l,r)の要素のうち[lower,upper)である要素数を返す.  
prev_value(l, r, upper) : 区間[l,r)の要素のうち upper の次に小さいものを返す.  
next_value(l, r, lower) : 区間[l,r)の要素のうち lower の次に大きいものを返す.  
## コード
```cpp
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

  WaveletMatrix() = default;

  WaveletMatrix(vector<T> v) : length(v.size()) {
    vector<T> l(length), r(length);
    for (int level = MAXLOG - 1; level >= 0; level--) {
      //ほかに分割した順列についての情報を持たせる場合はここに書く
      matrix[level] = SuccinctIndexableDictionary(length + 1);
      int left = 0, right = 0;
      for (unsigned long long i = 0; i < length; i++) {
        if (((v[i] >> level) & 1)) {
          matrix[level].set(i);// iが1-bitであったことを記録
          r[right++] = v[i]; //1-bitの要素を順序を保持して記録
        } else {
          l[left++] = v[i]; //0-bitの要素を順序を保持して記録
        }
      }
      mid[level] = left; //levelの中心はleft
      matrix[level].build(); //rank用の累積和を作成
      v.swap(l); 
      for (int i = 0; i < right; i++) {
        v[left + i] = r[i]; //0-bitの要素の後に1-bitの要素を順序を保持して記録
      }

      // 構築し終わった配列についての情報を持つならここに書く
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

  // [0, r]に存在する0-bitの個数（false）, 1-bitの個数(true)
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
      int cnt = matrix[level].rank(false, r) - matrix[level].rank(false, l); // [l, r)の0の個数
      bool f = cnt <= k;
      if (f) {
        ret |= T(1) << level; //bitを立てる
        k -= cnt;
      }
      tie(l, r) = succ(f, l, r, level); //選んだ側だけの区間に移動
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
}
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