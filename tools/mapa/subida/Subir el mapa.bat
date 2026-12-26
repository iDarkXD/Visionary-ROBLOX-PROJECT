@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 visionary_mapa.py & goto fin)
where python >nul 2>nul && (python visionary_mapa.py & goto fin)
echo Falta Python. Instalalo desde https://www.python.org/downloads/ y marca "Add python.exe to PATH".
pause
exit /b
:fin
if errorlevel 1 pause
