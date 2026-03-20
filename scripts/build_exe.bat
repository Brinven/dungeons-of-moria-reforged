@echo off
REM Build executable script for Dungeons of Moria: Reforged

cd /d "%~dp0\.."

echo Installing PyInstaller if needed...
python -m pip install pyinstaller --quiet

echo Building executable...
python -m PyInstaller --onefile --windowed --name "DungeonsOfMoria" --add-data "src/game/data;game/data" --add-data "assets;assets" --hidden-import=pygame main.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Build successful! Executable is in the 'dist' folder.
) else (
    echo.
    echo Build failed! Check errors above.
)

pause


