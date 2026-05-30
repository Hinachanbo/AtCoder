# Eratosthenes
## 概要
エラトステネスの篩を用いた高速素数判定、素因数分解、約数列挙  
エラトステネスの篩の構築 : O(NloglogN)  
素因数分解、約数列挙     : O(logN)
## コード
```cpp
struct Eratosthenes {
    vector<bool> isprime;
    vector<int> minfactor;
    Eratosthenes(int n) : isprime(n+1, true),
                          minfactor(n+1, -1) {
        isprime[1] = false;
        minfactor[1] = 1;

        for(int p = 2; p <= n; p++) {
            if(!isprime[p]) continue;
            minfactor[p] = p;
            for(int q = p*2; q <= n; q += p ) {
                isprime[q] = false;
                if(minfactor[q] == -1) minfactor[q] = p;
            }
        }
    }
        
    vector<pair<int,int>> factorize(int n) {
        vector<pair<int,int>> res;
        while(n > 1) {
            int p = minfactor[n];
            int exp = 0;
            while(minfactor[n] == p) {
                n /= p;
                exp++;
            }
            res.emplace_back(p,exp);
        }
        return res;
    }

    vector<int> divisors(int n) {
        vector<int> res({1});
        auto pf = factorize(n);

        for (auto p : pf) {
            int s = (int)res.size();
            for (int i = 0; i < s; ++i) {
                int v = 1;
                for (int j = 0; j < p.second; ++j) {
                    v *= p.first;
                    res.push_back(res[i] * v);
                }
            }
        }
        return res;
    }
};
```