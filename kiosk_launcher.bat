@echo off
setlocal

set "URL=http://192.168.0.101:5000/routing-cards/scan"

:: Find Chrome in its usual install locations
set "CHROME="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not defined CHROME if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined CHROME if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME=%LocalAppData%\Google\Chrome\Application\chrome.exe"

if not defined CHROME (
    echo Google Chrome was not found.
    pause
    exit /b 1
)

:: A separate profile folder makes kiosk mode work even if Chrome is already open
set "PROFILE=%LocalAppData%\ChromeKiosk"

start "" "%CHROME%" ^
  --kiosk "%URL%" ^
  --user-data-dir="%PROFILE%" ^
  --no-first-run ^
  --no-default-browser-check ^
  --disable-session-crashed-bubble ^
  --disable-infobars ^
  --noerrdialogs ^
  --overscroll-history-navigation=0

endlocal