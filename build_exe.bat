@echo off
python -m pip install --upgrade pyinstaller
pyinstaller --onefile --windowed --name RobocopySchnellstart robocopy_tool.py
echo.
echo Fertig! Die EXE liegt unter: dist\RobocopySchnellstart.exe
pause
