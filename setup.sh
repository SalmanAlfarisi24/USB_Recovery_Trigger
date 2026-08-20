#!/bin/bash

# USB Recovery Trigger - Setup (Linux/macOS)

echo "================================================"
echo "  USB Recovery Trigger - Setup Wizard (Unix)"
echo "================================================"
echo ""

# Cek root
if [ "$EUID" -ne 0 ]; then
    echo "[ERROR] Setup harus dijalankan sebagai root!"
    echo "Gunakan: sudo ./setup.sh"
    exit 1
fi
echo "[INFO] Hak akses root terkonfirmasi."
echo ""

# Cek Python
echo "[INFO] Mencari instalasi Python..."
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 tidak ditemukan!"
    echo "Install Python 3.8 atau lebih baru sesuai distro kamu."
    exit 1
fi
pyver=$(python3 --version 2>&1 | awk '{print $2}')
echo "[INFO] Python $pyver ditemukan."
echo ""

# Install dependencies
echo "[INFO] Menginstall dependencies dari requirements.txt..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[WARNING] Install dependencies gagal, coba upgrade pip..."
    python3 -m pip install --upgrade pip
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Gagal install dependencies! Coba manual: pip3 install -r requirements.txt"
        exit 1
    fi
fi
echo "[SUCCESS] Dependencies berhasil diinstall."
echo ""

# Cek dan download ADB & Fastboot untuk Linux
echo "[INFO] Memeriksa ADB & Fastboot tools..."
if [ ! -f "drivers/adb/adb" ]; then
    echo "[INFO] ADB tidak ditemukan, mendownload dari Google..."
    mkdir -p drivers/adb
    wget -O drivers/adb/platform-tools.zip https://dl.google.com/android/repository/platform-tools-latest-linux.zip
    if [ $? -ne 0 ]; then
        echo "[ERROR] Gagal download platform-tools! Cek koneksi internet."
        exit 1
    fi
    echo "[INFO] Ekstrak platform-tools.zip..."
    unzip -o drivers/adb/platform-tools.zip -d drivers/adb/
    mv drivers/adb/platform-tools/* drivers/adb/ 2>/dev/null
    rmdir drivers/adb/platform-tools 2>/dev/null
    rm drivers/adb/platform-tools.zip
    chmod +x drivers/adb/adb drivers/adb/fastboot
    echo "[SUCCESS] ADB & Fastboot berhasil diinstall."
else
    echo "[INFO] ADB & Fastboot sudah ada di drivers/adb/"
fi
echo ""

# Setup udev rules untuk Linux (biar USB detection jalan tanpa root tiap kali)
if [[ "$(uname)" == "Linux" ]]; then
    echo "[INFO] Menambahkan udev rules untuk akses USB..."
    cat > /etc/udev/rules.d/51-android.rules <<EOF
SUBSYSTEM=="usb", ATTR{idVendor}=="05c6", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="0e8d", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="04e8", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev"
EOF
    udevadm control --reload-rules
    udevadm trigger
    echo "[SUCCESS] Udev rules diterapkan."
fi

echo "================================================"
echo "[SUCCESS] Setup selesai!"
echo "Jalankan ./main.sh dengan sudo untuk memulai."
echo "================================================"