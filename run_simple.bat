@echo off
echo ========================================
echo Real-Time Word Count (Simple Version)
echo NO SPARK OR JAVA REQUIRED!
echo ========================================
echo.
echo Starting Socket Server...
start "Socket Server" cmd /k python socket_server.py

echo Waiting 2 seconds...
timeout /t 2 /nobreak >nul

echo Starting Word Count Application...
echo Web UI will open automatically at http://localhost:8080
echo.
python simple_word_count.py

pause
