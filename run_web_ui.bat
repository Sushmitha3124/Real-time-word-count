@echo off
echo Starting Real-Time Word Count Application with Web UI...
echo Make sure to start the socket server first (run_server.bat)
echo Web UI will be available at http://localhost:8080
python web_ui_word_count.py
pause