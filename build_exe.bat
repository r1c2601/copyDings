@echo off
python -m pip install --upgrade pip pyinstaller reportlab
pyinstaller --onefile --windowed --clean --name CopyDings robocopy_werkbank.py
echo.
echo Fertig! CopyDings v1.0 liegt unter: dist\CopyDings.exe
pause
