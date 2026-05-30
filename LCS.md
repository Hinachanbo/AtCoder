# LCS
## 概要
最長共通部分文字列
## コード
```cpp
string s,t; // 何かしらの文字列
int si = s.size();
int ti = t.size();
vector<vector<int>> dp(si+1, vector<int>(ti+1));
REP(bi,1,si+1)REP(ai,1,ti+1) {
    dp[bi][ai] = (s[bi-1] == t[ai-1]) ? dp[bi-1][ai-1] + 1 : max(dp[bi-1][ai], dp[bi][ai-1]);
}
```
```cpp
vector<int> a; // n個の要素が入っている
vector<int> lis = {-1};
REP(i,n) {
    auto it = lower_bound(ALL(lis), a[i]);
    if(it == lis.end()) lis.push_back(a[i]);
    else *it = a[i];
}
cout << lis.size() - 1 << endl;
```