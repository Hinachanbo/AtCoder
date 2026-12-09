vector<pair<char, int>> encode(const string& str) {
    int n = (int)str.size();
    vector<pair<char, int>> ret;
    for (int l = 0; l < n;) {
        int r = l + 1;
        for (; r < n && str[l] == str[r]; r++) {};
        ret.push_back({str[l], r - l});
        l = r;
    }
    return ret;
}

template<typename T>
vector<pair<T,int>> encode(const vector<T>& vec) {
    int n = (int)vec.size();
    vector<pair<T,int>> ret;
    for (int l = 0; l <n;) {
        int r = l + 1;
        for(; r< n && vec[l] == vec[r]; r++) {};
        ret.push_back({vec[l], r-l});
        l = r;
    }
    return ret;
}