#!/bin/bash

# USB Recovery Trigger - Main Wrapper (Linux/macOS)
# Jalankan dengan sudo

echo "================================================"
echo "  USB Recovery Trigger v1.0.0"
echo "================================================"
echo ""

# Cek root
if [ "$EUID" -ne 0 ]; then
    echo "[ERROR] Harus dijalankan sebagai root!"
    echo "Gunakan: sudo ./main.sh"
    exit 1
fi

# Cek Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 tidak ditemukan!"
    echo "Install Python 3.8+ sesuai distro kamu."
    exit 1
fi

# Jalankan main.py
echo "[INFO] Menjalankan USB Recovery Trigger..."
python3 main.py

if [ $? -ne 0 ]; then
    echo "[ERROR] Terjadi kesalahan saat menjalankan tool."
    echo "Cek log di atas untuk detail."
else
    echo "[SUCCESS] Tool selesai dijalankan."
fi

echo ""