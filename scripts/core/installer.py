#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Driver Installer Module
Menginstall driver USB untuk berbagai chipset (Qualcomm, MTK, WinUSB, ADB)
Secara otomatis mendeteksi OS dan menggunakan metode yang sesuai.
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path

# Tambahkan path utils
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.logger import Logger

log = Logger()

class DriverInstaller:
    def __init__(self):
        self.os_name = platform.system()
        self.os_release = platform.release()
        # Path ke folder drivers (root/drivers/)
        self.drivers_dir = Path(__file__).parent.parent.parent / 'drivers'
        self.arch = platform.machine()
        if self.arch == 'AMD64' or self.arch == 'x86_64':
            self.arch = 'x64'
        elif self.arch == 'ARM64':
            self.arch = 'arm64'
        else:
            self.arch = 'x86'

    def install_all(self) -> bool:
        """Install semua driver yang diperlukan berdasarkan OS"""
        if self.os_name == 'Windows':
            return self._install_windows()
        elif self.os_name == 'Linux':
            return self._install_linux()
        elif self.os_name == 'Darwin':
            return self._install_mac()
        else:
            log.error(f"Unsupported OS: {self.os_name}")
            return False

    def _install_windows(self) -> bool:
        """Install driver di Windows menggunakan pnputil / devcon"""
        log.info("Installing drivers on Windows...")
        success = True

        # Daftar driver yang akan diinstall
        driver_folders = [
            ('adb', 'android_winusb.inf'),
            ('qualcomm', 'qcser.inf'),
            ('mtk', 'mtk_usb.inf'),
            ('winusb', 'winusb.inf')
        ]

        for folder, inf_file in driver_folders:
            inf_path = self.drivers_dir / folder / inf_file
            if not inf_path.exists():
                log.warning(f"Driver not found: {inf_path}")
                continue

            log.info(f"Installing driver: {inf_file} from {folder}")
            try:
                # Gunakan pnputil untuk install driver
                cmd = ['pnputil', '/add-driver', str(inf_path), '/install']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    log.success(f"Driver {inf_file} installed successfully")
                else:
                    log.warning(f"Driver {inf_file} installation failed: {result.stderr}")
                    # Coba metode alternatif: devcon
                    if not self._install_with_devcon(str(inf_path)):
                        success = False
            except Exception as e:
                log.error(f"Error installing {inf_file}: {e}")
                success = False

        # Install WinUSB via devcon untuk libusb compatibility
        if not self._install_winusb():
            log.warning("WinUSB installation partially failed, but tool may still work")

        return success

    def _install_with_devcon(self, inf_path: str) -> bool:
        """Install driver menggunakan devcon (fallback)"""
        devcon_path = self.drivers_dir / 'tools' / 'devcon.exe'
        if not devcon_path.exists():
            log.warning("devcon.exe not found, skipping fallback")
            return False

        try:
            cmd = [str(devcon_path), 'install', inf_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success(f"Driver installed via devcon: {inf_path}")
                return True
            else:
                log.warning(f"devcon install failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"devcon error: {e}")
            return False

    def _install_winusb(self) -> bool:
        """Install WinUSB driver untuk libusb"""
        log.info("Installing WinUSB driver...")
        # Coba install menggunakan Zadig CLI (jika tersedia)
        zadig_path = self.drivers_dir / 'tools' / 'zadig.exe'
        if zadig_path.exists():
            try:
                cmd = [str(zadig_path), '/install', '/guid', '{F72FE0D4-CBCB-407D-8814-9ED673D0DD6B}']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    log.success("WinUSB installed via Zadig")
                    return True
                else:
                    log.warning(f"Zadig WinUSB install failed: {result.stderr}")
            except Exception as e:
                log.error(f"Zadig error: {e}")
        # Jika tidak ada, install via pnputil (sudah dilakukan di _install_windows)
        return True  # Anggap sukses

    def _install_linux(self) -> bool:
        """Setup udev rules dan install packages di Linux"""
        log.info("Configuring drivers on Linux...")
        try:
            # Tambahkan udev rules untuk akses USB
            udev_rules = """
# Android/Qualcomm
SUBSYSTEM=="usb", ATTR{idVendor}=="05c6", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="0e8d", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="04e8", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="12d1", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="2b4c", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="22b8", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="0bb4", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="2717", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="2c86", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTR{idVendor}=="1ebf", MODE="0666", GROUP="plugdev"
"""
            rules_file = '/etc/udev/rules.d/51-android.rules'
            with open(rules_file, 'w') as f:
                f.write(udev_rules)
            subprocess.run(['udevadm', 'control', '--reload-rules'], check=True)
            subprocess.run(['udevadm', 'trigger'], check=True)
            log.success("Udev rules added")

            # Coba install packages yang mungkin diperlukan
            try:
                subprocess.run(['apt-get', 'update'], check=False, timeout=10)
                subprocess.run(['apt-get', 'install', '-y', 'android-tools-adb', 'android-tools-fastboot', 'libusb-1.0-0-dev'], check=False, timeout=60)
            except:
                log.warning("Could not install packages, may need manual install")
            return True
        except Exception as e:
            log.error(f"Linux driver setup failed: {e}")
            return False

    def _install_mac(self) -> bool:
        """Setup driver di macOS"""
        log.info("Configuring drivers on macOS...")
        try:
            # Install libusb via homebrew jika ada
            if shutil.which('brew'):
                subprocess.run(['brew', 'install', 'libusb'], check=False, timeout=60)
                subprocess.run(['brew', 'install', 'android-platform-tools'], check=False, timeout=60)
                log.success("Packages installed via Homebrew")
            else:
                log.warning("Homebrew not found, install manually: brew install libusb android-platform-tools")
            return True
        except Exception as e:
            log.error(f"macOS driver setup failed: {e}")
            return False