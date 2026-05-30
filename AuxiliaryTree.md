# Auxiliary Tree
## 概要
木の圧縮（入力に含まれるノードとそのLCAのみからなる木）  
オイラーツアー+Sparse Table -> Auxiliary Tree  
オイラーツアー：https://qiita.com/recuraki/items/72e37eb9be9f71bc623a
## コード
```cpp
const int N = 1000000;
const int NL = 19;
int fs[N]; // discovering
int ls[N]; // finishing
int depth[N]; // depth
int st[NL][3*N]; //Sparse Table
int lg[3*N]; // Sparse Tableの計算用

int cur;
vector<int> g[N];
vector<int> g0[N];

//前計算としてオイラーツアーとSparse Tableを計算してLCAを求める
void ett_dfs(int v, int p, int d) {
  st[0][fs[v] = cur++] = v; //fs[v] = cur++で最初に訪れた時間を記録
  depth[v] = d;
  for(int w : g[v]) {
    if(w == p) continue; //親は無視
    ett_dfs(w, v, d+1); //子ノードを再帰的に探索
    st[0][cur++] = v;
  }
  ls[v] = cur-1;//finishingを記録
}

void construct() {
  cur = 0;
  // Euler tour technique
  ett_dfs(0, -1, 0);
  lg[0] = lg[1] = 0;
  // lg[i]はfloor(log2(i)) Sparse Tableの区間長に対して2の何乗あればよいか求める
  for(int i=2; i<=cur; ++i) lg[i] = lg[i >> 1] + 1;

  // Sparse Table
  for(int i=0, b=1; i<lg[cur]; ++i, b<<=1) {
    for(int j=0; j<(cur - (b<<1) + 1); ++j) {
      //長さk=2^(i+1)の区間の[j,j+k)の深さの浅いノードを記録
      st[i+1][j] = (depth[st[i][j]] <= depth[st[i][j+b]] ? st[i][j] : st[i][j+b]);
    }
  }
}

bool cmp_at(int x, int y) {
  return fs[x] < fs[y]; //最初に出現した順の比較
}

inline int lca(int u, int v) {
  int x = fs[u], y = fs[v];
  if(x > y) swap(x, y);
  int l = lg[y - x + 1];
  return (depth[st[l][x]] <= depth[st[l][y - (1 << l) + 1]] ? st[l][x] : st[l][y - (1 << l) + 1]);
}

// 頂点vsを含むAuxiliary Treeを構築する
// 結果はg0に入る
// 返り値はAuxiliary Treeの根頂点
int stk[2*N];
inline int auxiliary_tree(vector<int> &vs, vector<int> g0[N]) {
  sort(vs.begin(), vs.end(), cmp_at);
  int k = vs.size();
  for(int i=0; i<k-1; ++i) {
    vs.push_back(lca(vs[i], vs[i+1]));
  }
  sort(vs.begin(), vs.end(), cmp_at);
  int prv = -1;
  int cur = 0; //深さ
  int si = vs.size();
  for(int i=0; i<si; ++i) {
    int v = vs[i];
    if(prv == v) continue;
    while(cur > 0 && ls[stk[cur-1]] < fs[v]) --cur;
    if(cur > 0) {
      g0[stk[cur-1]].push_back(v);
    }
    g0[v].clear();
    stk[cur++] = v;
    prv = v;
  }
  return stk[0];
}
```