# Convex Hull Trick
## 概要
複数の一次関数の最小値を求める
ABC289G 最大値を求める（a,bそれぞれ-をかけ、getも-をかける）
## コード
```cpp
template<typename T> class CHT {
private:
    using ptt = pair<T, T>;
    bool check(ptt l1, ptt l2, ptt l3) {
        return (l2.first - l1.first) * (l3.second - l2.second) >= (l2.second - l1.second) * (l3.first - l2.first);
    }
    T f(int i, T x) const {
        return lines[i].first * x + lines[i].second;
    }
public:
    vector<ptt> lines;
    int head;
    CHT() : head(0) {}

    void add(T a, T b) {
        ptt line(a, b);
        while ((int)lines.size() >= 2 && check(lines[lines.size() - 2], lines.back(), line)) {
            lines.pop_back();
        }
        lines.emplace_back(line);
    }

    // Pointer method: requires x to be monotonic (e.g., increasing)
    T get_pointer(T x) {
        while ((int)lines.size() - head >= 2 && f(head, x) >= f(head + 1, x)) {
            head++;
        }
        return f(head, x);
    }

    // Binary search method: for arbitrary x values
    T get_binary(T x) const {
        int low = -1, high = (int)lines.size() - 1;
        while (high - low > 1) {
            int mid = (high + low) / 2;
            if (f(mid, x) >= f(mid + 1, x)) {
                low = mid;
            } else {
                high = mid;
            }
        }
        return f(high, x);
    }
};
```