@echo off
REM Batch script to run Django server on Windows
REM Run this from the WATTRIX root directory

cd /d %~dp0
cd ..

REM Set PYTHONPATH to include parent directory
set PYTHONPATH=%CD%;%PYTHONPATH%

cd backend
python manage.py runserver


