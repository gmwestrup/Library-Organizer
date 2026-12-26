@echo off
REM Builds the standalone Library Organizer program (one .exe, no Python
REM needed to run it) into the repo's dist folder, e.g.
REM     dist\Library-Organizer-v2.1.2.exe
REM The GitHub Release workflow builds the same file for every release.
REM Needs Python 3.10+ from python.org (with the "py" launcher).
cd /d "%~dp0"
echo Installing build tools and the app's packages...
py -m pip install --upgrade pyinstaller -r requirements.txt
if errorlevel 1 goto fail
tasklist /FI "IMAGENAME eq LibraryOrganizer.exe" 2>nul | find /I "LibraryOrganizer.exe" >nul
if not errorlevel 1 (
  echo Closing the Library Organizer that is still open...
  taskkill /IM LibraryOrganizer.exe /F >nul 2>&1
  timeout /t 2 /nobreak >nul
)
py ..\tools\build_exe.py
if errorlevel 1 goto fail
echo.
echo Done. The program is in the dist folder at the top of the repo.
pause
exit /b 0
:fail
echo.
echo Build failed - see the messages above.
pause
exit /b 1
