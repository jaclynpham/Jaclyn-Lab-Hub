@echo off
setlocal
cd /d "%~dp0"
if exist "..\..\work\turning-view-env\Scripts\python.exe" (
  "..\..\work\turning-view-env\Scripts\python.exe" -c "import vtkmodules, numpy" >nul 2>&1
  if not errorlevel 1 (
    "..\..\work\turning-view-env\Scripts\python.exe" viewer.py
    if errorlevel 1 goto failed
    exit /b
  )
)
if not exist ".viewer-env\Scripts\python.exe" (
  where py >nul 2>&1
  if errorlevel 1 (
    python -m venv ".viewer-env"
  ) else (
    py -3 -m venv ".viewer-env"
  )
  if errorlevel 1 goto failed
)
".viewer-env\Scripts\python.exe" -c "import vtkmodules, numpy" >nul 2>&1
if errorlevel 1 (
  ".viewer-env\Scripts\python.exe" -m pip install numpy vtk
  if errorlevel 1 goto failed
)
".viewer-env\Scripts\python.exe" viewer.py
if not errorlevel 1 exit /b
:failed
echo The viewer requires Python 3, NumPy and VTK. See README.md.
pause
exit /b 1
