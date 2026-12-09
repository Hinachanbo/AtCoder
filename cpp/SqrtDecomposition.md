template <class S, auto op, auto e, auto inv = nullptr, int B = -1>
struct SqrtDecomposition {
    int n, b;
    vector<S> dat, block;

    SqrtDecomposition() = default;
    explicit SqrtDecomposition(int n) : SqrtDecomposition(vector<S>(n, e())) {}
    explicit SqrtDecomposition(const vector<S>& v) : n(v.size()), b(B == -1 ? max(1, (int)sqrt(n)) : B), dat(v), block((n + b - 1) / b, e()) {
        for (int i = 0; i < n; i++) block[i / b] = op(block[i / b], dat[i]);
    }

    void set(int k, const S& x) {
        static_assert(!is_same_v<decltype(inv), nullptr_t>);
        assert(0 <= k && k < n);
        block[k / b] = op(op(block[k / b], inv(dat[k])), x);
        dat[k] = x;
    }

    S add(int k, const S& x) {
        assert(0 <= k && k < n);
        block[k / b] = op(block[k / b], x);
        return dat[k] = op(dat[k], x);
    }

    S get(int k) {
        assert(0 <= k && k < n);
        return dat[k];
    }

    S prod(int l, int r) {
        assert(0 <= l && l <= r && r <= n);
        int lb = l / b, rb = r / b;
        S res = e();
        for (int i = l; i < min(r, (lb + 1) * b); i++) res = op(res, dat[i]);
        if (lb == rb) return res;
        for (int i = lb + 1; i < rb; i++) res = op(res, block[i]);
        for (int i = rb * b; i < r; i++) res = op(res, dat[i]);
        return res;
    }
};