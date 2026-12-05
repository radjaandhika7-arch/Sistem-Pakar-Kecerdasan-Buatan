@echo off
title Sistem Pakar Diagnosis Komputer dan Laptop
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Virtual environment .venv tidak ditemukan.
  echo Pastikan file BAT ini berada di folder utama sistem-pakar-komputer.
  pause
  exit /b 1
)
echo Menjalankan Sistem Pakar Diagnosis Komputer dan Laptop...
".venv\Scripts\python.exe" -m streamlit run app.py
echo.
echo Server Streamlit sudah berhenti.
pause
