# CartesianTree
## 概要

## コード
```cpp
template<class T> struct CartesianTree {
    ll root;
    vector<ll> par, left, right;

    CartesianTree() : root(0) {}
    CartesianTree(const vector<T>& v) :
        root(0), par(v.size(), -1), left(v.size(), -1), right(v.size(), -1) {
            vector<ll> st;
            REP(i,v.size()) {
                ll last = -1;
                while(!st.empty() && v[st.back()] > v[i]) {
                    last = st.back();
                    st.pop_back();
                }

                if(!st.empty()) {
                    par[i] = st.back();
                    right[st.back()] = i;
                }else{
                    root = i;
                }

                if(last != -1) {
                    par[last] = i;
                    left[i] = last;
                }

                st.push_back(i);
            }
        }
};
```