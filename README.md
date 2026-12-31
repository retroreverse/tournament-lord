# T-LORD (`RTSLORD.DLL`)

Unified MajorBBS / Worldgroup source repository (DOS + NT + support utilities).

## Status Summary

| Field | Value |
|---|---|
| **Module / Game** | T-LORD |
| **DLL / Binary ID(s)** | `RTSLORD.DLL` |
| **Version(s)** | 1.26 (DOS & NT) |
| **DOS Platform** | Yes (BC++ 4.52 NE16) |
| **NT Platform** | Yes (BC++ 5.0 PE32) |
| **DOS Byte-Exact** | Whole-DLL Exact (`cmp -s` exit 0) |
| **NT Byte-Exact** | Whole-DLL Exact (`rtslord.DLL`, `cmp -s` exit 0) |
| **Humanization** | Full (Paladine-polished) |
| **Source Unification** | Unified `src/` (`#ifdef GCWINNT`, 5 merged files) + DOS & NT whole-DLL byte-exact harnesses |
| **Support Utilities** | None |

## Build & Verification

```bash
python3 build.py                 # build & verify all targets (DOS, NT, utils)
python3 build.py --target dos    # DOS only (or BUILD_TARGET=dos)
python3 build.py --target nt     # NT only  (or BUILD_TARGET=nt)
python3 build.py --target utils  # support utilities only
```

Original per-target handoff and recovery notes are preserved in `dos/`, `nt/`, `utils/`, or `docs/`.

## Historical Bugs & DOS/NT Notes

> Original quirks are preserved on the `byte-exact` tag; all applied fixes are listed under **Release Notes** below.

- **DOS vs. NT Audit Notes:**
  - **P0 (NT `NT-1`):** `load_player_file` misparses DOS `PLAYER.DAT` (236 B stride) at 248 B, triggers empty repair, and **wipes `PLAYER.DAT` to 0 records** at init.
  - **P1 (NT `NT-2`):** `convert_player_records` writes uninitialized stack bytes to disk; unbounded `strcpy`; unchecked `fopen`; 4-node cap reads `lordlist[-1]`.
  - **P1 (Shared `SH-1`/`SH-2`):** Level-12 draw hits record 131 (past EOF); any level outside `1..12` permanently truncates `PLAYER.DAT`.
- **Preserved original bugs / `(sic)` quirks:**
  - `RTSLORD.C`: /* (sic) counts records copied, never read; written volatile only so the compiler keeps the counter the original code increments */
  - `RTSLORD.C`: /* records copied; never read (sic) */
  - `RTSLORD.C`: /* Tests whether a file exists by opening it for reading. Returns 1 when it can be opened, 0 when it cannot. (sic) The file pointer is close
  - `RTSLORD.C`: /* Formats a number with a comma between each group of three digits (1234567 becomes 1,234,567). The digits are taken from the end of the de
  - `RTSLORD.C`: /* Like refresh_list_from_chan_a but for the second channel (chan_b), the account whose number is kept in the player record at +0x277. The r
  - `RTSLORD.C`: /* (sic) the text says "people playing" but the number is the count of accounts */
- **Documented match-only forms, quirks & divergences (from original handoff/recovery docs):**
  - *Result:*
    - Names of files and functions.** `RTSLORD.C`, `RTSLORD2.C` and `RTSLORD3.C` are chosen
    - The message file.** `RTSLORD.MSG` is not part of this package; `RTSLORD.H` has the numbers the
    - Add-on modules.** The interface for add-on in-game modules was read only as far as the code

## Release Notes (Patched / Dual-Platform)

See [`RELEASE_NOTES.md`](./RELEASE_NOTES.md) for the full sysop changelog, bug fixes, and DOS/NT design choices.
- **`PLAYER.DAT` Wipe Protection (`NT-1` / `SH-2`):** Hardened `load_player_file()` in `src/RTSLORD.C` so a DOS-vs-NT record stride mismatch (236 B vs 248 B) or out-of-range player level (`< 1` or `> 12`) no longer triggers empty-file repair that wipes `PLAYER.DAT` to 0 records; bad levels are clamped safely to `1..12`.
- **Uppercase `SHORT`/`LONG` String-Literal Corruptions:** Fixed `"SHORT Sword"` → `"Short Sword"`, `"LONG Sword"` → `"Long Sword"`, and player dialogue (`"so LONG"`, `"as LONG as"`, `"LONG white beard"`, `"SOOO LONG!"`) across 10 files.
- **Remaining `SHORT` Straggler:** Fixed `"her hair is too SHORT."` → `"her hair is too short."` in `RTSLORD3.C`.
- **Uppercase `DOUBLE` Weapon String (`S13`):** Fixed `"DOUBLE Bladed Sword"` → `"Double Bladed Sword"` in `src/RTSLORD2.C` and `nt-whole/RTSLORD2.C`.

## Preservation & Rights Disclaimer

I claim **no ownership, copyright, or rights of any kind** over this software or this reconstructed source code. All rights remain with the original author(s) and rights holder(s).

This full decompilation is shared solely for historical preservation, education, bug fixing, and keeping decades-old software running on modern systems where the original source code is no longer publicly available. With modern LLMs, anyone can already decompile legacy binaries like this on their own—by sharing the finished reconstruction, I hope to save others from repeating the exact same compute-heavy experiments, wasting time, money, and electricity, and driving up power and GPU prices for everyone else.

- **If you are the original rights holder and lost your source code:** You are completely free to take this reconstruction and make it your own.
- **If you are the original rights holder and do not want this code hosted here:** Please contact me and I will gladly remove the reconstructed source code right away. If removed, I will replace it with a deterministic decompiler and script pipeline so that anyone who already owns an original binary can regenerate the code locally without needing an LLM—avoiding the wasted power, money, time, and hardware/energy cost of repeating the work.
