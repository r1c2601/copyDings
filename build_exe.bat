@echo off
setlocal
cd /d "%~dp0"
python -m pip install --upgrade pip pyinstaller reportlab
python -m PyInstaller --onefile --windowed --clean --icon=copydings.ico --name CopyDings robocopy_werkbank.py
echo.
echo Fertig! EXE liegt unter: dist\CopyDings.exe
pause
