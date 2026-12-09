template <typename T>
using vc = vector<T>;
#define FOR(i, a, b) for (int i = a; i < int(b); ++i)
#define len(x) int(size(x))

using mint = modint1000000007;

vc<mint> convolution(const vc<mint> &F, const vc<mint> &G) {
  int n = len(F), m = len(G);
  vc<mint> H(n + m - 1);
  FOR(i, 0, n) FOR(j, 0, m) H[i + j] += (F[i] * G[j]);
  return H;
}

mint Bostan_Mori(vc<mint> P, vc<mint> Q, ll K) {
  int d = len(Q) - 1;
  while (K > 0) {
    vc<mint> Q_minus(d + 1);
    FOR(i, 0, d + 1) Q_minus[i] = (i & 1 ? -Q[i] : Q[i]);
    vc<mint> U = convolution(P, Q_minus);
    vc<mint> V = convolution(Q, Q_minus);
    P.clear(), Q.clear();
    for (int i = K % 2; i < len(U); i += 2) P.push_back(U[i]);
    for (int i = 0; i < len(V); i += 2) Q.push_back(V[i]);
    K /= 2;
  }
  return P[0];
}