# Static Top Tree

## コード
```cpp
enum Type { Vertex, Compress, Rake, AddEdge, AddVertex };

// g must be a rooted tree
struct StaticTopTree {
  vector<vector<int>>& g;
  int root;             // an index of the root in g
  int stt_root;         // an index of the root in static top tree
  vector<int> P, L, R;  // parent, left child, right child
  vector<Type> T;       // type of vertices
  int add_buf;          // a variable for the member function

  StaticTopTree(vector<vector<int>>& _g, int _root = 0) : g(_g), root(_root) {
    int n = g.size();
    P.resize(4 * n, -1), L.resize(4 * n, -1), R.resize(4 * n, -1);
    T.resize(4 * n, Type::Vertex);
    add_buf = n;
    build();
  }

 private:
  int dfs(int c) {
    int s = 1, best = 0;
    for (int& d : g[c]) {
      int t = dfs(d);
      s += t;
      if (best < t) best = t, swap(d, g[c][0]);
    }
    return s;
  }
  int add(int k, int l, int r, Type t) {
    if (k == -1) k = add_buf++;
    P[k] = -1, L[k] = l, R[k] = r, T[k] = t;
    if (l != -1) P[l] = k;
    if (r != -1) P[r] = k;
    return k;
  }
  pair<int, int> merge(const vector<pair<int, int>>& a, Type t) {
    if (a.size() == 1) return a[0];
    int u = 0;
    for (auto& [_, s] : a) u += s;
    vector<pair<int, int>> b, c;
    for (auto& [i, s] : a) (u > s ? b : c).emplace_back(i, s), u -= s * 2;
    auto [i, si] = merge(b, t);
    auto [j, sj] = merge(c, t);
    return {add(-1, i, j, t), si + sj};
  }
  pair<int, int> compress(int i) {
    vector<pair<int, int>> chs{add_vertex(i)};
    while (!g[i].empty()) chs.push_back(add_vertex(i = g[i][0]));
    return merge(chs, Type::Compress);
  }
  pair<int, int> rake(int i) {
    vector<pair<int, int>> chs;
    for (int j = 1; j < (int)g[i].size(); j++) chs.push_back(add_edge(g[i][j]));
    return chs.empty() ? make_pair(-1, 0) : merge(chs, Type::Rake);
  }
  pair<int, int> add_edge(int i) {
    auto [j, sj] = compress(i);
    return {add(-1, j, -1, Type::AddEdge), sj};
  }
  pair<int, int> add_vertex(int i) {
    auto [j, sj] = rake(i);
    return {add(i, j, -1, j == -1 ? Type::Vertex : Type::AddVertex), sj + 1};
  }
  void build() {
    dfs(root);
    auto [i, n] = compress(root);
    stt_root = i;
  }
};
```
Path : 境界が2つ存在する区間  
topからの値  
bottomからの値  
持ちたい値  
Bottom : 境界が1つ存在する区間  
topからの値  
持ちたい値  
vertex : 頂点1つ
compress : (top) p <-> c (bottom)  
rake : 側枝合成（部分木の合成・木DPと似ている）  
add_edge : Pathを側枝に変換（端点が1増える）
add_vertex : 頂点iをclusterつける（clusterが外側へ提供する候補値を返す）
```cpp
struct Path {}; 
struct Point {};
Path vertex(int i) {};
Path compress(Path p, Path c) {};
Point rake(Point l, Point r) {};
Point add_edge(Path d) {};
Path add_vertex(Point d, int i) {};
```