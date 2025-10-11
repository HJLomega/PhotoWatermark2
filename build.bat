@echo off
echo Building PhotoWatermark standalone executable...
echo.

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo Cleaning previous build...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"

echo Building executable...
pyinstaller --clean --noconfirm build_exe.py

echo.
echo Build completed!
echo.
echo Executable location: dist\PhotoWatermark.exe
echo.
echo To test the application, run: dist\PhotoWatermark.exe
echo.

pause