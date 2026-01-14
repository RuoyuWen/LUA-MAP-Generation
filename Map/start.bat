@echo off
echo Starting Lua Map Generator...
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting backend server...
cd backend
python app.py
pause
