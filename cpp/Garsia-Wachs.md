ll Garsia_Wachs(vector<ll>& x){
    /*
    順序付きの重み列が与えられたとき、隣接する要素のみをマージできるという制約の下で、
    全体のマージコストを最小化する
    双方向リストを使いながら、木の構造をボトムアップに構築している
    */
    list<ll> w;
    for (auto d : x){
        w.push_back(d);
    }
    ll ans = 0;
    auto it = w.begin();
    while((int)w.size() > 1){
        auto it2 = next(it);
        auto it3 = next(it2);
        if (it3 == w.end() || *it <= *it3){
            // 右に重い要素しかなければ、左とマージするしかない
            ll sum = *it + *it2;
            ans += sum;
            w.erase(it);
            w.erase(it2);
            auto now = it3;
            while(now != w.begin() && *prev(now) < sum){
                now--;
            }
            it = w.insert(now, sum);
            if (it != w.begin()){
                it--;
            }
            if (it != w.begin()){
                it--;
            }
        }
        else {
            it++;
        }
    }
    return ans;
}