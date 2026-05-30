# BellmanFord
```cpp
// 辺
struct Edge {
  int from;
  int to;
  int cost;
};

// ベルマンフォード法（経路再構築・負閉路検出対応）
// distances: 全要素 INFL で初期化しておく
// 戻り値: 負の閉路が存在するかどうか（true: 負閉路あり）
bool BellmanFord(const std::vector<Edge>& edges, std::vector<long long>& distances, int startIndex, int targetIndex, std::vector<int>& path) {
  distances[startIndex] = 0;
  std::vector<int> p(distances.size(), -1);
  bool changed = false;

  for (size_t i = 0; i < distances.size(); ++i) {
    changed = false;
    for (const auto& edge : edges) {
      if (distances[edge.from] == INFL) continue;
      long long d = distances[edge.from] + edge.cost;
      if (d < distances[edge.to]) {
        distances[edge.to] = d;
        p[edge.to] = edge.from;
        changed = true;
      }
    }
    if (!changed) break;
  }

  if (changed) {
    for (size_t i = 0; i < distances.size(); ++i) {
      for (const auto& edge : edges) {
        if (distances[edge.from] == INFL) continue;
        long long d = distances[edge.from] + edge.cost;
        if (d < distances[edge.to]) {
          distances[edge.to] = -INFL;
        }
      }
    }
  }

  if ((distances[targetIndex] != INFL) && (distances[targetIndex] != -INFL)) {
    for (int i = targetIndex; i != -1; i = p[i]) {
      path.push_back(i);
    }
    std::reverse(path.begin(), path.end());
  }

  return changed;
}
```