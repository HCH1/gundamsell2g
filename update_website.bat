@echo off
cd /d "%~dp0"
echo ==========================================
echo N1 MECHA WORKS - Website Refresh
echo ==========================================
echo.
echo Reading product_catalog.xlsx and JPG photos...
py -3 generate_html.py
if errorlevel 1 python generate_html.py
if errorlevel 1 (
  echo.
  echo ERROR: HTML update failed.
  echo Check that Python 3 and openpyxl are installed.
  echo If needed run: py -3 -m pip install openpyxl
  pause
  exit /b 1
)
echo.
echo SUCCESS: index.html updated from latest Excel and images.
echo Open index.html in your browser to preview.
pause
