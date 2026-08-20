@echo off
title USB Recovery Trigger
color 0A
echo ================================================
echo   USB Recovery Trigger v1.0.0
echo ================================================
echo.

:: Pindah ke direktori tempat main.bat berada
cd /d "%~dp0"

:: Cek admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Harus dijalankan sebagai Administrator!
    echo Klik kanan main.bat -^> Run as administrator
    pause
    exit /b 1
)

:: Cek Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python tidak ditemukan!
    echo Install Python 3.8+ dan pastikan ada di PATH.
    pause
    exit /b 1
)

:: Jalankan main.py
echo [INFO] Menjalankan USB Recovery Trigger...
python main.py

if %errorlevel% neq 0 (
    echo [ERROR] Terjadi kesalahan saat menjalankan tool.
    echo Cek log di atas untuk detail.
) else (
    echo [SUCCESS] Tool selesai dijalankan.
)

echo.
pause