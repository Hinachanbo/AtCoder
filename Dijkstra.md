# ダイクストラ法
```cpp
ll INFL = 1e18;
// 辺の情報
struct Edge {
  int to;      // 行先
  int cost;    // コスト
};

using Graph = std::vector<std::vector<Edge>>;

// { distance, from }
using Pair = std::pair<long long, int>;

// ダイクストラ法 (経路再構築付き)
// startIndex から targetIndex までの最短経路を path に格納
void Dijkstra(const Graph& graph, std::vector<long long>& distances, int startIndex, int targetIndex, std::vector<int>& path) {
  std::vector<int> p(distances.size(), -1);
  std::priority_queue<Pair, std::vector<Pair>, std::greater<Pair>> q;
  q.emplace((distances[startIndex] = 0), startIndex);

  while (!q.empty()) {
    const long long distance = q.top().first;
    const int from = q.top().second;
    q.pop();

    if (distances[from] < distance) continue;

    for (const auto& edge : graph[from]) {
      const long long d = distances[from] + edge.cost;
      if (d < distances[edge.to]) {
        p[edge.to] = from;
        q.emplace((distances[edge.to] = d), edge.to);
      }
    }
  }

  // 最短経路の再構築
  if (distances[targetIndex] != INFL) {
    for (int i = targetIndex; i != -1; i = p[i]) {
      path.push_back(i);
    }
    std::reverse(path.begin(), path.end());
  }
}
```