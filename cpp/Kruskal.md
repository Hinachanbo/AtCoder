# 最小全域木（Kruskal法）
```cpp
// Union-Find（素集合管理） + Kruskal法による最小全域木構築
class UnionFind {
public:
    ll n;
    vector<ll> parent;
    vector<ll> siz;
    map<ll, vector<ll>> group;

    UnionFind(ll n_) : n(n_), parent(n_), siz(n_, 1) {
        for (ll i = 0; i < n; i++) parent[i] = i;
    }

    ll root(ll x) {
        if (parent[x] == x) return x;
        return parent[x] = root(parent[x]);
    }

    void unite(ll x, ll y) {
        ll rx = root(x);
        ll ry = root(y);
        if (rx == ry) return;
        if (siz[rx] < siz[ry]) swap(rx, ry);
        siz[rx] += siz[ry];
        parent[ry] = rx;
    }

    bool same(ll x, ll y) {
        return root(x) == root(y);
    }

    ll size(ll x) {
        return siz[root(x)];
    }

    void grouping() {
        REP(i, n) root(i);
        REP(i, n) group[parent[i]].push_back(i);
    }

    void clear() {
        REP(i, n) parent[i] = i;
        siz = vector<ll>(n, 1);
        group.clear();
    }
};

// 辺の構造体
struct Edge {
    ll u, v, cost;
    bool operator<(const Edge& e) const { return this->cost < e.cost; }
};

// Kruskal法による最小全域木構築
ll Kruskal(vector<Edge>& edges, ll n) {
    sort(ALL(edges));
    UnionFind uf(n);
    ll ret = 0;
    ll used = 0;
    for (auto e : edges) {
        if (!uf.same(e.u, e.v)) {
            uf.unite(e.u, e.v);
            ret += e.cost;
            used++;
        }
    }
    if (used != n - 1) return 1e18;
    return ret;
}
```