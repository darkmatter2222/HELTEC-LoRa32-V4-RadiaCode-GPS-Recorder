"""Run the same native suites using GCC and an existing Unity source checkout.
Usage: python scripts/run_native_standalone.py /path/to/Unity/src
No network, device or production-server access is performed.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('unity_src',type=Path)
    args=ap.parse_args()
    unity=args.unity_src.resolve()
    root=Path(__file__).resolve().parents[1]
    if not (unity/'unity.c').is_file():ap.error('Expected Unity src directory containing unity.c')
    with tempfile.TemporaryDirectory(prefix='v4-native-') as folder:
        out=Path(folder)
        subprocess.run(['gcc','-c',str(unity/'unity.c'),'-I'+str(unity),'-o',str(out/'unity.o')],check=True)
        for suite in sorted((root/'test').glob('test_*_native')):
            exe=out/suite.name
            subprocess.run(['g++','-std=c++17','-pthread','-I'+str(unity),
                            *map(str,suite.glob('*.cpp')),str(out/'unity.o'),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__=='__main__':main()
