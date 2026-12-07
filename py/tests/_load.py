"""テスト用: py/ 以下のライブラリをパス指定で読み込む（math/ string/ が標準ライブラリと衝突しないように）"""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    """load("ds/segtree") -> モジュール"""
    path = os.path.join(ROOT, rel + ".py")
    spec = importlib.util.spec_from_file_location("lib_" + rel.replace("/", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
