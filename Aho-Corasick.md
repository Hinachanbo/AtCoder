# Aho-Corasick
## 概要
文字列に対して文字列の辞書の各要素を探す文字列検索アルゴリズム  
「いぬ」や「ねこ」という文字列の辞書からTrie木とfailure linkを作成しておくことで、
辞書に含まれる語が検索したい文字列内に存在するかを高速で判定することができる。  
計算量はO(S+W)　（Sは検索したい文字列長、Wは辞書の文字列長の総和）   
正規表現による検索だとO(S*N)　（Nは辞書の文字列数）  
検索したい文字列が長い場合や、検知したい文字列数が多い場合に有用である。  
ゲームのNGワードを伏字にするような仕組みはこのアルゴリズムが使われている。
## コード
```cpp
struct AhoCorasick {
    struct Node {
        int nxt[26];
        int fail;
        bool ng;
        vector<int> out;
        Node() {
            memset(nxt, 0, sizeof(nxt));
            fail = 0;
            ng = false;
        }
    };

    vector<Node> t;

    AhoCorasick() {
        t.push_back(Node());
    }

    vector<string> words;

    void add(string s) {
        int id = words.size();
        words.push_back(s);

        int v = 0;

        for(char ch: s) {
            int c = ch - 'a';
            if(!t[v].nxt[c]) {
                t[v].nxt[c] = t.size();
                t.push_back(Node());
            }
            v = t[v].nxt[c];
        }
        t[v].ng = true;
        t[v].out.push_back(id);
    }

    void build() {
        queue<int> q;

        REP(c, 26) {
            int to = t[0].nxt[c];
            if(to) {
                t[to].fail = 0;
                q.push(to);
            }
        }

        while(!q.empty()) {
            int v = q.front();
            q.pop();
            REP(c, 26) {
                int &to = t[v].nxt[c];
                if(to) {
                    int f = t[v].fail;
                    while(f && !t[f].nxt[c]) f = t[f].fail;
                    if(t[f].nxt[c]) f = t[f].nxt[c];
                    t[to].fail = f;
                    t[to].ng |= t[f].ng;
                    for(int x : t[f].out) {
                        t[to].out.push_back(x);
                    }
                    q.push(to);
                } else to = t[t[v].fail].nxt[c];
            }
        }
    }
};
```
<br><br><br><br><br><br>
## 実装例
"thehousewasbuiltonahill"に"il"や"built"がどのインデックスに含まれるかを検索
```cpp
int main(){
    AhoCorasick aho = AhoCorasick();
    aho.add("il");
    aho.add("built");
    aho.build();
    
    string t = "thehousewasbuiltonahill";

    int v = 0;
    REP(i, t.size()) {
        char ch = t[i];
        int c = ch - 'a';
        v = aho.t[v].nxt[c];

        for(int id : aho.t[v].out) {
            cout << "found: "
                 << aho.words[id]
                 << " at position "
                 << i - aho.words[id].size() + 1
                 << endl;
        }
    }
}
```
出力
```cpp
found: il at position 10
found: built at position 8
found: il at position 17
```