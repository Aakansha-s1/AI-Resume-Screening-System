@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  py -m venv venv
)
call venv\Scripts\activate
python -m pip install -r requirements.txt
echo.
echo Starting AI Resume Screening System...
python app.py
pause
