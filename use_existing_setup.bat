@echo off
setlocal
cd /d "%~dp0"
title VRU-Guard - Reuse your Python installation
set "OLD=%~1"
echo.
echo   Select the ORIGINAL VRU-Guard folder, the one with your working run_windows.bat.
echo   This launcher reads its Python environment. It does not modify your old project.
echo.
if defined OLD goto validate
for /f "usebackq delims=" %%G in (`powershell.exe -NoProfile -STA -Command "Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.FolderBrowserDialog; $d.ShowNewFolderButton=$false; $d.Description='Choose the original VRU-Guard folder with your working Python setup'; if ($d.ShowDialog() -eq 'OK') { $d.SelectedPath }"`) do set "OLD=%%G"
if not defined OLD goto help
:validate
if exist "%OLD%\VRU-Guard\.venv\Scripts\python.exe" set "OLD=%OLD%\VRU-Guard"
if not exist "%OLD%\.venv\Scripts\python.exe" goto help
if not exist "%OLD%\vru_guard\risk.py" goto help
if not exist "%OLD%\run_windows.bat" goto help
set "PYTHONDONTWRITEBYTECODE=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=2"
set "OMP_NUM_THREADS=2"
echo   Open http://127.0.0.1:8502 if your browser does not start.
echo   Press Ctrl+C to stop this dashboard.
"%OLD%\.venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502 --server.headless false --browser.serverAddress 127.0.0.1
if errorlevel 1 goto help
exit /b 0
:help
echo.
echo   Choose the original VRU-Guard folder that contains .venv and app.py.
echo   You can also drag that original folder onto use_existing_setup.bat.
echo   If your old setup is missing, double-click run_windows.bat in this new folder.
pause
exit /b 1
