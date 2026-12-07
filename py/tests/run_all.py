"""全テストを実行する: python3 py/tests/run_all.py [絞り込み文字列]"""
import glob
import os
import subprocess
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
pat = sys.argv[1] if len(sys.argv) > 1 else ""
ng = []
files = sorted(glob.glob(os.path.join(here, "test_*.py")))
for f in files:
    name = os.path.basename(f)
    if pat not in name:
        continue
    t = time.time()
    r = subprocess.run([sys.executable, f], capture_output=True, text=True)
    ok = r.returncode == 0
    print(f"{'OK' if ok else 'NG'}  {name}  ({time.time() - t:.1f}s)")
    if not ok:
        ng.append(name)
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
print(f"\n{'ALL OK' if not ng else 'FAILED: ' + ', '.join(ng)}")
sys.exit(1 if ng else 0)
