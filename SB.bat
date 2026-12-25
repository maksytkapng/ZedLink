@echo off
cd /d "%~dp0"
if "%1"=="" (set "NAME=ZedLink") else (set "NAME=%1")

echo [1/2] Installing dependencies: cryptography and PyInstaller...
python -m pip install -r requirements.txt
if errorlevel 1 goto :fail

echo [2/2] Building %NAME%.exe...
python -m PyInstaller --clean --noconfirm --onefile --icon=app.ico --name "%NAME%" zedlink.py
if errorlevel 1 goto :fail

echo.
echo Done: dist\%NAME%.exe
pause
exit /b 0

:fail
echo.
echo Build failed. Install Python 3.10+ and check your internet connection, then run SB.bat again.
pause
exit /b 1
