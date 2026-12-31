#!/usr/bin/env python3
"""Unified build & verification entry point for Tournament LORD 1.26 (DOS + NT).

Usage:
    python3 build.py                   # build DOS and NT targets
    python3 build.py --target dos      # DOS only
    python3 build.py --target nt       # NT only
    python3 build.py --verify          # verify byte-exactness against reference DLLs
"""
import argparse, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGETS = {
    'dos': ('dos', ['python3', 'build.py']),
    'nt':  ('nt',  ['python3', 'build.py']),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', default=os.environ.get('BUILD_TARGET', 'all'), choices=['all', 'dos', 'nt'])
    ap.add_argument('--verify', action='store_true', help='Verify byte-exactness against reference DLLs')
    args = ap.parse_args()
    groups = ['dos', 'nt'] if args.target == 'all' else [args.target]
    rc = 0
    for g in groups:
        rel, cmd = TARGETS[g]
        full_cmd = cmd + (['--verify'] if args.verify else [])
        print(f'=== [{g}] ({rel}) -> {" ".join(full_cmd)} ===', flush=True)
        r = subprocess.run(full_cmd, cwd=ROOT / rel)
        if r.returncode != 0:
            rc = r.returncode
    return rc

if __name__ == '__main__':
    raise SystemExit(main())
