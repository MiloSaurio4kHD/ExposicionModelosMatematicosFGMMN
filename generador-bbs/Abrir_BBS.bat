@echo off
rem Abre la aplicacion con doble clic. Requiere Python 3.8 o superior.
cd /d "%~dp0"

py -3 -c "import tkinter" >nul 2>nul
if not errorlevel 1 (
  start "" pyw -3 bbs_app.py
  exit /b
)

python -c "import tkinter" >nul 2>nul
if not errorlevel 1 (
  start "" pythonw bbs_app.py
  exit /b
)

echo.
echo  No se encontro Python 3 con Tkinter en este equipo.
echo  1. Descargue Python de https://www.python.org/downloads/
echo  2. Al instalarlo, marque la casilla "Add python.exe to PATH".
echo  3. Vuelva a abrir este archivo.
echo.
pause
