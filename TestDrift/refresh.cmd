@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto run
where py >nul 2>nul
if errorlevel 1 goto python
py -3.12 -m venv .venv
if not errorlevel 1 goto setup
py -3 -m venv .venv
if errorlevel 1 exit /b 1
goto setup
:python
python -m venv .venv
if errorlevel 1 exit /b 1
:setup
:run
if exist .venv\testdrift-installed-v1 goto refresh
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 exit /b 1
echo installed>.venv\testdrift-installed-v1
:refresh
".venv\Scripts\python.exe" src\run.py %*
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" src\verify.py
exit /b %errorlevel%
