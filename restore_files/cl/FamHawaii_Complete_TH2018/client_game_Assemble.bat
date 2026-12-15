@echo off
rem Fam Hawaii: copy compiled client (exe/dll) into client_game\Bin, then set server IP.
cd /d "%~dp0"
echo === Fam Hawaii client assembly ===
set /p ART=Folder of unzipped artifact "client-win32-thai" (e.g. C:\Downloads\client-win32-thai): 
if not exist "%ART%\Nksp.exe" (
  for /r "%ART%" %%F in (Nksp.exe) do if exist "%%F" set ART2=%%~dpF
)
if defined ART2 set ART=%ART2%
if not exist "%ART%\Nksp.exe" ( echo Nksp.exe not found in "%ART%" & pause & exit /b 1 )
if not exist "client_game\Bin" mkdir "client_game\Bin"
copy /y "%ART%\*.exe" "client_game\Bin\" >nul
copy /y "%ART%\*.dll" "client_game\Bin\" >nul
set /p LOD=Path of new itemAll.lod (Enter to skip): 
if not "%LOD%"=="" copy /y "%LOD%" "client_game\Data\itemAll.lod" >nul
set /p IP=Server IP (VPS public IP): 
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0client_tools\Install-FamHawaii.ps1" -ClientDir "%~dp0client_game" -ServerIP "%IP%"
echo.
echo Done. Start game: client_game\Start-FamHawaii.bat
pause
