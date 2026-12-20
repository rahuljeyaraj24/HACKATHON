@echo off
setlocal
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=2"
set "OMP_NUM_THREADS=2"
cd /d "%~dp0"
title VRU-Guard 1.1 - Road risk audit
echo.
echo   VRU-Guard   /   Road risk audit
echo   Keep this window open while using the dashboard.
echo.
if exist ".venv\Scripts\python.exe" goto setup
echo Looking for Python 3.12 or 3.11, 64-bit...
py -3.12 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv .venv
    goto setup
)
py -3.11 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv .venv
    goto setup
)
python -c "import sys,struct;assert sys.version_info[:2] in [(3,11),(3,12)] and struct.calcsize('P')==8" >nul 2>&1
if errorlevel 1 goto needpython
python -m venv .venv
:setup
set "VP=.venv\Scripts\python.exe"
if not exist "%VP%" goto fail
if exist ".venv\guard-complete-v1" goto start
echo First run only - installing the CPU version. Keep the internet connected.
"%VP%" -m pip install --upgrade pip
if errorlevel 1 goto fail
"%VP%" -m pip install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.8.0 torchvision==0.23.0
if errorlevel 1 goto fail
"%VP%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
"%VP%" -m pip check
if errorlevel 1 goto fail
"%VP%" -c "from vru_guard.engine import open_model; import streamlit,cv2,lap,imageio_ffmpeg; open_model('cpu')"
if errorlevel 1 goto fail
echo OK>".venv\guard-complete-v1"
:start
echo The dashboard opens in your browser. If needed, visit http://127.0.0.1:8502
"%VP%" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502 --server.headless false --browser.serverAddress 127.0.0.1
if errorlevel 1 goto fail
exit /b 0
:needpython
echo Install 64-bit Python 3.12 or 3.11 from python.org first.
echo Choose "Add python.exe to PATH" and install the Python launcher.
echo Then double-click run_windows.bat again.
pause
exit /b 1
:fail
echo.
echo VRU-Guard could not start. See the error above and the Troubleshooting section of README.md.
echo Check your internet connection. Retry by double-clicking run_windows.bat.
pause
exit /b 1
