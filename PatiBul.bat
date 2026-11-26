@echo off
title Pati Bul Sunucusu
echo Sunucu baslatiliyor, lutfen bekleyin...
cd /d "%~dp0"
start "Pati Bul Server" cmd /c python app.py
timeout /t 3 >nul
start http://127.0.0.1:5000
exit