@echo off
cd /d "%~dp0"
title ZiWeiDouShu-Book
if "%~1"=="" (
  python serve.py 5280
) else (
  python serve.py %*
)
pause
