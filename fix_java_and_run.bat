@echo off
echo Fixing Java path and starting Spark application...
echo.

REM Set JAVA_HOME with quotes to handle special characters
set "JAVA_HOME=C:\Users\sushm\Downloads\openlogic-openjdk-jre-11.0.29+7-windows-x64 (1)\openlogic-openjdk-jre-11.0.29+7-windows-x64"

echo JAVA_HOME set to: %JAVA_HOME%
echo.

REM Add Java bin to PATH
set "PATH=%JAVA_HOME%\bin;%PATH%"

echo Starting Socket Server in background...
start "Socket Server" cmd /k python socket_server.py

echo Waiting 3 seconds for socket server to start...
timeout /t 3 /nobreak >nul

echo.
echo Starting Spark Application with Web UI...
echo The web UI will be available at http://localhost:8080
echo.
python web_ui_word_count.py

pause
