# Release Notes — Tournament LORD v1.26-fixed (DOS + NT)

## What's Fixed / New in This Release

- **Remaining `SHORT` Straggler:** Fixed `"her hair is too SHORT."` → `"her hair is too short."` in `RTSLORD3.C`.
- **`PLAYER.DAT` Wipe Protection (`NT-1` / `SH-2`):** Hardened `load_player_file()` in `src/RTSLORD.C` so a DOS-vs-NT record stride mismatch (236 B vs 248 B) or out-of-range player level (`< 1` or `> 12`) no longer triggers empty-file repair that wipes `PLAYER.DAT` to 0 records; bad levels are clamped safely to `1..12`.
- **Uppercase `SHORT`/`LONG` String-Literal Corruptions:** Fixed `"SHORT Sword"` → `"Short Sword"`, `"LONG Sword"` → `"Long Sword"`, and player dialogue (`"so LONG"`, `"as LONG as"`, `"LONG white beard"`, `"SOOO LONG!"`) across 10 files.

## DOS vs NT Behavioral & Compatibility Choices

- Kept per-edition `PLAYER.DAT` record stride (236 B DOS, 248 B NT) via `#ifdef GCWINNT` so existing boards keep their player files intact, while adding the stride-mismatch guard so dropping a DOS `PLAYER.DAT` onto NT fails safely instead of wiping it.

## Sysop Installation

1. Back up your existing module `.DLL`, `.MSG`/`.MCV`, and `.DAT` files.
2. Unzip the matching release package (`*-dos.zip` for MajorBBS 6.2 / Worldgroup 2 DOS, or `*-nt.zip` for Worldgroup 3.x NT) into your BBS server directory.
3. Run `CNF` / Worldgroup Configuration to verify module options and restart the BBS.
4. To reproduce the original unmodified shipping binary, check out the frozen `byte-exact` tag/branch in this Git repository.
- **Uppercase `DOUBLE` Weapon String (`S13`):** Fixed `"DOUBLE Bladed Sword"` → `"Double Bladed Sword"` in `src/RTSLORD2.C` and `nt-whole/RTSLORD2.C`.
