vector<pair<ll,ll>> prime(ll n) {
    vector<pair<ll,ll>> ret;
    for(ll i = 2; i * i <= n; i++) {
        if(n % i == 0) {
            int p = 0;
            while(n % i == 0) {
                n /= i;
                p++;
            }
            ret.push_back({i,p});
        }
    }
    if(n != 1) ret.push_back({n,1});
    return ret;
}