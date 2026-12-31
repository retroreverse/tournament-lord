@echo off
rem Native DOS build script for Tournament LORD 1.26 (RTSLORD.DLL)
if "%BC_DIR%"=="" set BC_DIR=C:\BC45
if "%WG_INC%"=="" set WG_INC=C:\WGSDEV\INC
if "%WG_LIB%"=="" set WG_LIB=C:\WGSDEV\LIB
if "%PHAR_DIR%"=="" set PHAR_DIR=C:\PHARLAP
if not exist obj mkdir obj
if not exist out mkdir out
%BC_DIR%\BIN\BCC.EXE -c -ml -2 -w- -K -k- -N- -d -I..\src -I%WG_INC% -I%BC_DIR%\INCLUDE -I%PHAR_DIR%\INC -nobj ..\src\RTSLORD.C ..\src\RTSLORD2.C ..\src\RTSLORD3.C
if errorlevel 1 exit /b 1
%BC_DIR%\BIN\TLINK.EXE /Twd /s /n %PHAR_DIR%\BC4\LIB\C0PHDLL + obj\RTSLORD + obj\RTSLORD2 + obj\RTSLORD3, out\RTSLORD.DLL, out\RTSLORD.MAP, %PHAR_DIR%\BC4\LIB\PHAPI %WG_LIB%\GALIMP %WG_LIB%\GSBLIMP, RTSLORD.DEF
