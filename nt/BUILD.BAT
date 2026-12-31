@echo off
rem Native Win32/Worldgroup 3.x NT build script for Tournament LORD 1.26 (RTSLORD.DLL)
if "%BC_DIR%"=="" set BC_DIR=C:\BC5
if "%WG_INC%"=="" set WG_INC=C:\WG3DEV\INC
if "%WG_LIB%"=="" set WG_LIB=C:\WG3DEV\LIB
if not exist obj mkdir obj
if not exist out mkdir out
%BC_DIR%\BIN\BCC32.EXE -c -P- -w- -DGCWINNT -DSTATIC= -3 -Od -k- -a4 -d -K -I..\src -I%WG_INC% -I%BC_DIR%\INCLUDE -nobj ..\src\RTSLORD.C ..\src\RTSLORD2.C ..\src\RTSLORD3.C
if errorlevel 1 exit /b 1
%BC_DIR%\BIN\TLINK32.EXE -V3.10 -Tpd -ap -m -L%BC_DIR%\LIB %BC_DIR%\LIB\C0D32.OBJ + obj\RTSLORD.OBJ + obj\RTSLORD2.OBJ + obj\RTSLORD3.OBJ, out\RTSLORD.DLL, out\RTSLORD.MAP, %BC_DIR%\LIB\CW32MTI.LIB %BC_DIR%\LIB\IMPORT32.LIB %WG_LIB%\wgserver.lib %WG_LIB%\galgsbl.lib, RTSLORD.DEF
