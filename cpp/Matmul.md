# 行列累乗
```cpp
template<class T>
using Matrix = vector<vector<T>>;

template<class T>
Matrix<T> mul(const Matrix<T> &A, const Matrix<T> &B) {
    int n = A.size();

    Matrix<T> C(n, vector<T>(n));

    REP(i,n){
        REP(k,n){
            if(A[i][k] == 0) continue;

            REP(j,n){
                C[i][j] += A[i][k] * B[k][j];
            }
        }
    }

    return C;
}

template<class T>
Matrix<T> mpow(Matrix<T> A, long long e) {
    int n = A.size();

    Matrix<T> R(n, vector<T>(n));

    REP(i,n) R[i][i] = 1;

    while(e){
        if(e & 1) R = mul(R, A);

        A = mul(A, A);

        e >>= 1;
    }

    return R;
}
```