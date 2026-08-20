@echo off
title USB Recovery Trigger - Setup
color 0A
echo ================================================
echo   USB Recovery Trigger - Setup Wizard (Windows)
echo ================================================
echo.

:: Cek hak admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Setup harus dijalankan sebagai Administrator!
    echo Klik kanan setup.bat -^> Run as administrator
    pause
    exit /b 1
)

echo [INFO] Hak akses administrator terkonfirmasi.
echo.

:: Cek Python
echo [INFO] Mencari instalasi Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python tidak ditemukan di sistem!
    echo Install Python 3.8 atau lebih baru dari python.org
    echo Pastikan opsi "Add Python to PATH" dicentang saat instalasi.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set pyver=%%i
echo [INFO] Python %pyver% ditemukan.
echo.

:: Install dependencies
echo [INFO] Menginstall dependencies dari requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [WARNING] Install dependencies gagal, coba upgrade pip...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Gagal install dependencies! Coba manual: pip install -r requirements.txt
        pause
        exit /b 1
    )
)
echo [SUCCESS] Dependencies berhasil diinstall.
echo.

:: Download ADB & Fastboot (kalo belum ada di drivers/adb/)
echo [INFO] Memeriksa ADB & Fastboot tools...
if not exist "drivers\adb\adb.exe" (
    echo [INFO] ADB tidak ditemukan, mendownload dari Google...
    mkdir drivers\adb 2>nul
    curl -L -o drivers\adb\platform-tools.zip https://dl.google.com/android/repository/platform-tools-latest-windows.zip
    if %errorlevel% neq 0 (
        echo [ERROR] Gagal download platform-tools! Cek koneksi internet.
        pause
        exit /b 1
    )
    echo [INFO] Ekstrak platform-tools.zip...
    powershell -command "Expand-Archive -Force drivers\adb\platform-tools.zip drivers\adb\"
    move drivers\adb\platform-tools\* drivers\adb\ 2>nul
    rmdir drivers\adb\platform-tools 2>nul
    del drivers\adb\platform-tools.zip
    echo [SUCCESS] ADB & Fastboot berhasil diinstall.
) else (
    echo [INFO] ADB & Fastboot sudah ada di drivers\adb\
)
echo.

:: Setup selesai
echo ================================================
echo [SUCCESS] Setup selesai!
echo Jalankan main.bat sebagai Administrator untuk memulai.
echo ================================================
pause