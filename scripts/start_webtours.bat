@echo off
rem Démarre Apache de WebTours (chemin modifiable via WEBTOURS_HOME)
if "%WEBTOURS_HOME%"=="" set "WEBTOURS_HOME=D:\web tours\WebTours"
tasklist /FI "IMAGENAME eq httpd.exe" | find /I "httpd.exe" >nul && (echo WebTours deja demarre & exit /b 0)
start "WebTours" /MIN "%WEBTOURS_HOME%\bin\httpd.exe" -d "%WEBTOURS_HOME%"
powershell -NoProfile -Command "for($i=0;$i -lt 30;$i++){try{(Invoke-WebRequest http://127.0.0.1:1080/WebTours/index.htm -UseBasicParsing -TimeoutSec 2)|Out-Null;exit 0}catch{Start-Sleep 1}};exit 1"
