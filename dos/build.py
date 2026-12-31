#!/usr/bin/env python3
"""Build RTSLORD.DLL (Tournament LORD 1.26, DOS) from ../src/ using Borland C++ 4.52 + Phar Lap."""
import hashlib, os, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'src'
KIT = Path(os.environ.get('WG2_KIT', Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'research/wg200-patches'))
DOS_ZIP = Path(os.environ.get('DOS_REF_ZIP', Path.home().joinpath(
    'Claude/ibw/bbs/software/MAJORBBS-WORLDGROUP/2 Modules/Games/Tournament LORD/Tournament LORD 1.26 DOS.zip')))
UNITS = ['RTSLORD', 'RTSLORD2', 'RTSLORD3']

def main():
    verify = '--verify' in sys.argv
    out_dir = HERE / 'out'
    out_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        (w / 'OBJ').mkdir()
        for f in ('LORD.H', 'RTSLORD.H', 'RTSLORD.C', 'RTSLORD2.C', 'RTSLORD3.C'):
            shutil.copyfile(SRC / f, w / f)
        shutil.copyfile(HERE / 'RTSLORD.DEF', w / 'RTSLORD.DEF')
        cfg = (KIT / 'work/base200/src/makdll.cfg').read_text('latin1').replace('\x1a', ' ').split()
        (w / 'COMPILE.CFG').write_text('\r\n'.join(
            [t for t in cfg if not t.startswith('-n')] + [r'-IW:\;S:\;B:\INCLUDE;P:\INC', r'-nW:\OBJ', '-g0']
        ) + '\r\n', newline='')
        (w / 'TURBOC.CFG').write_text('')
        (w / 'TLINK.CFG').write_text('')
        (w / 'BUILD.LNK').write_text('\r\n'.join([
            r'P:\BC4\LIB\C0PHDLL +', r'OBJ\RTSLORD +', r'OBJ\RTSLORD2 +', r'OBJ\RTSLORD3',
            'RTSLORD', 'RTSLORD /m', r'P:\BC4\LIB\PHAPI L:\GALIMP L:\GSBLIMP /Twd /s /n', 'RTSLORD'
        ]) + '\r\n', newline='')
        bat = ['@echo off', 'w:'] + [f'b:\\bin\\bcc +compile.cfg {u}.C > {u}.LOG' for u in UNITS] + [
            r'b:\bin\tlink @BUILD.LNK > LINK.LOG', 'exit']
        (w / 'RUN.BAT').write_text('\r\n'.join(bat) + '\r\n', newline='')
        conf = ['[cpu]', 'cycles = max', '[dosbox]', 'memsize = 32', '[autoexec]',
                f'mount b "{KIT / "toolchain/BC45"}"', f'mount p "{KIT / "toolchain/PHAR312"}"',
                f'mount s "{KIT / "work/base200/src"}"', f'mount l "{KIT / "toolchain/WG20DLIB"}"',
                f'mount w "{w}"', 'w:', 'call RUN.BAT', 'exit']
        (w / 'dosbox.conf').write_text('\n'.join(conf) + '\n')
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
        env.pop('DISPLAY', None); env.pop('WAYLAND_DISPLAY', None)
        subprocess.run(['dosbox-staging', '-conf', str(w / 'dosbox.conf'), '-noprimaryconf'],
                       cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180, check=True)
        dll = w / 'RTSLORD.DLL'
        if not dll.exists():
            for u in UNITS + ['LINK']:
                lg = w / f'{u}.LOG'
                if lg.exists():
                    print(f'=== {u}.LOG ===\n' + lg.read_text('latin1')[-600:])
            return 1
        dst = out_dir / 'RTSLORD.DLL'
        shutil.copy2(dll, dst)
        data = dst.read_bytes()
        print(f'DOS RTSLORD.DLL: {len(data)} bytes  sha256={hashlib.sha256(data).hexdigest()}')
        if verify:
            with zipfile.ZipFile(DOS_ZIP) as zf:
                ref = zf.read('RTSLORD.DLL')
            ok = (data == ref)
            print(f'DOS byte-exact: {"IDENTICAL" if ok else "DIFFERENT"} (ref={len(ref)} B)')
            return 0 if ok else 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
