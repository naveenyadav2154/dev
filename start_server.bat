@echo off
echo ========================================
echo AI Personal Finance Agent - Startup
echo ========================================
echo.

cd backend

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting server...
echo.
echo API will be available at: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo To view the UI: Open frontend/index.html in your browser
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause