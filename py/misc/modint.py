class ModInt:
    __slots__ = ("x",)
    MOD = 998244353

    def __init__(self, x=0):
        self.x = x % self.MOD

    @staticmethod
    def _val(o):
        return o.x if isinstance(o, ModInt) else o

    def __add__(self, o): return ModInt(self.x + self._val(o))
    def __sub__(self, o): return ModInt(self.x - self._val(o))
    def __rsub__(self, o): return ModInt(self._val(o) - self.x)
    def __mul__(self, o): return ModInt(self.x * self._val(o))
    def __truediv__(self, o): return ModInt(self.x * pow(self._val(o), -1, self.MOD))
    def __rtruediv__(self, o): return ModInt(self._val(o) * pow(self.x, -1, self.MOD))
    def __pow__(self, n): return ModInt(pow(self.x, n, self.MOD))
    def __neg__(self): return ModInt(-self.x)
    __radd__ = __add__
    __rmul__ = __mul__

    def __eq__(self, o): return self.x == self._val(o) % self.MOD
    def __hash__(self): return hash(self.x)
    def __int__(self): return self.x
    def __repr__(self): return str(self.x)