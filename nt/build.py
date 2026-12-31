#!/usr/bin/env python3
"""Build RTSLORD.DLL (Tournament LORD 1.26, Worldgroup NT) from ../src/ using Borland C++ 5.0."""
import datetime, hashlib, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'src'
BC = Path(os.environ.get('BC5_DIR', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'research/nt-gsbl/toolchain/BC5'))
SDK = Path(os.environ.get('WG3_LIB', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'research/elwynor-rebuilds/ezeglobs/build/nt-sdk'))
INC = Path(os.environ.get('WG3_INC', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'reconstructions/lord-nt-decomp/vendor/inc'))
FAKETIME = Path(os.environ.get('FAKETIME_LIB', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'research/elwynor-rebuilds/ezedmpst/classic/EZEDMPST/libfaketime.so.1'))
NT_REF = Path(os.environ.get('NT_REF_DLL', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'research/nextgen-bbs/linux-live/byo-all/lord/RTSLORD.DLL'))
UNITS = ['RTSLORD', 'RTSLORD2', 'RTSLORD3']
CFLAGS = ['-c', '-P-', '-w-', '-DGCWINNT', '-DSTATIC=', '-3', '-Od', '-k-', '-a4', '-d', '-K']

def win(p: Path) -> str:
    return 'Z:' + str(p).replace('/', '\\')

def pe_link_time(ref_path: Path) -> datetime.datetime:
    data = ref_path.read_bytes()
    pe = int.from_bytes(data[0x3c:0x40], 'little')
    stamp = int.from_bytes(data[pe + 8:pe + 12], 'little')
    d, c = stamp & 0xffff, stamp >> 16
    return datetime.datetime(1980 + (d >> 9), (d >> 5) & 15, d & 31, c >> 11, (c >> 5) & 63, (c & 31) * 2)

def main():
    verify = '--verify' in sys.argv
    out_dir = HERE / 'out'
    out_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        pfx = w / 'wine'
        env = dict(os.environ, DISPLAY='', WINEDEBUG='-all',
                   WINEDLLOVERRIDES='winemenubuilder.exe=d;winedbg.exe=d',
                   TZ='UTC', WINEPREFIX=str(pfx))
        subprocess.run(['wineboot', '-u'], cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        inc = ';'.join(win(p) for p in (SRC, INC, BC / 'INCLUDE'))
        for u in UNITS:
            r = subprocess.run(['wine', str(BC / 'BIN/BCC32.EXE'), *CFLAGS, '-I' + inc,
                                '-o' + win(w / (u + '.OBJ')), win(SRC / (u + '.C'))],
                               cwd=w, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            if r.returncode != 0:
                print(f'BCC32 {u} FAILED:\n' + r.stdout[-1200:])
                return 1
        libs = [BC / 'LIB/CW32MTI.LIB', BC / 'LIB/IMPORT32.LIB', SDK / 'wgserver.lib', SDK / 'galgsbl.lib']
        objs = [BC / 'LIB/C0D32.OBJ'] + [w / (u + '.OBJ') for u in UNITS]
        rsp = w / 'LINK.RSP'
        rsp.write_text('-V3.10 -Tpd -ap -m -L' + win(BC / 'LIB') + ' ' +
                       '+'.join(map(win, objs)) + ',' + win(w / 'rtslord.DLL') + ',' +
                       win(w / 'rtslord.MAP') + ',' + '+'.join(map(win, libs)) + ',' + win(HERE / 'RTSLORD.DEF') + '\n')
        if verify and NT_REF.exists() and FAKETIME.exists():
            subprocess.run(['wineserver', '-k'], cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            dt = pe_link_time(NT_REF)
            fake = dict(env, LD_PRELOAD=str(FAKETIME), FAKETIME=dt.strftime('%Y-%m-%d %H:%M:%S'),
                        FAKETIME_DONT_FAKE_MONOTONIC='1')
            subprocess.Popen(['wineserver', '-p'], cwd=w, env=fake, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            time.sleep(1.0)
            try:
                r = subprocess.run(['wine', str(BC / 'BIN/TLINK32.EXE'), '@' + win(rsp)],
                                   cwd=w, env=fake, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            finally:
                subprocess.run(['wineserver', '-k'], cwd=w, env=fake, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            r = subprocess.run(['wine', str(BC / 'BIN/TLINK32.EXE'), '@' + win(rsp)],
                               cwd=w, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            subprocess.run(['wineserver', '-k'], cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode != 0 or not (w / 'rtslord.DLL').exists():
            print('TLINK32 FAILED:\n' + r.stdout[-1200:])
            return 1
        dst = out_dir / 'RTSLORD.DLL'
        shutil.copy2(w / 'rtslord.DLL', dst)
        data = dst.read_bytes()
        print(f'NT  RTSLORD.DLL: {len(data)} bytes  sha256={hashlib.sha256(data).hexdigest()}')
        if verify:
            ref = NT_REF.read_bytes()
            ok = (data == ref)
            print(f'NT  byte-exact: {"IDENTICAL" if ok else "DIFFERENT"} (ref={len(ref)} B)')
            return 0 if ok else 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
