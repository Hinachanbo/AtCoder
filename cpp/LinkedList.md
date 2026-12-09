struct Linkedlist {
    vector<int> prev, next;
    vector<bool> alive;
    static constexpr int HEAD = 0;
    static constexpr int TAIL = 1;

    Linkedlist(int n) {
        prev.resize(n, -1);
        next.resize(n, -1);
        alive.assign(n, false);

        alive[HEAD] = alive[TAIL] = true;
        next[HEAD] = TAIL;
        prev[TAIL] = HEAD;
    }

    void build(int n) {
        for(int i = 2; i < n+2; i++) push_back(i);
    }

    int left(int x) {
        return prev[x];
    }

    int right(int x) {
        return next[x];
    }

    void erase(int x) {
        assert(x != HEAD && x != TAIL);
        alive[x] = false;
        next[prev[x]] = next[x];
        prev[next[x]] = prev[x];
    }

    void insert(int x, int id) {
        // xの後ろに挿入
        assert(alive[x]);
        assert(!alive[id]);
        alive[id] = true;
        int R = next[x];
        prev[id] = x;
        next[id] = R;
        next[x] = id;
        prev[R] = id;
    }

    void push_front(int id) {
        insert(HEAD,id);
    }

    void push_back(int id) {
        insert(prev[TAIL],id);
    }

    void print() {
        for(int cur = next[HEAD]; cur != TAIL; cur = next[cur]) {
            cout << cur << ' ';
        }
        cout << endl;
    }

};