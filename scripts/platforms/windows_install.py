#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Windows Platform Installer
Menginstall driver USB di Windows menggunakan berbagai metode:
- pnputil (built-in)
- devcon (Microsoft tool)
- Driver Store (direct INF installation)
"""

import os
import sys
import subprocess
import ctypes
import shutil
from pathlib import Path
from typing import List, Optional

# Tambahkan path parent
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.logger import Logger

log = Logger()

class WindowsInstaller:
    def __init__(self):
        self.drivers_dir = Path(__file__).parent.parent.parent / 'drivers'
        self.arch = 'x64' if platform.machine().endswith('64') else 'x86'
        self.is_admin = self._check_admin()

    def _check_admin(self) -> bool:
        """Cek apakah running sebagai administrator"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False

    def _run_pnputil(self, inf_path: str) -> bool:
        """Install driver menggunakan pnputil"""
        cmd = ['pnputil', '/add-driver', inf_path, '/install']
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success(f"pnputil: {inf_path} installed")
                return True
            else:
                log.warning(f"pnputil failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"pnputil error: {e}")
            return False

    def _run_devcon(self, inf_path: str) -> bool:
        """Install driver menggunakan devcon (Microsoft Device Console)"""
        devcon_path = self.drivers_dir / 'tools' / 'devcon.exe'
        if not devcon_path.exists():
            log.warning("devcon.exe not found, skipping")
            return False
        
        cmd = [str(devcon_path), 'install', inf_path]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success(f"devcon: {inf_path} installed")
                return True
            else:
                log.warning(f"devcon failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"devcon error: {e}")
            return False

    def install_adb_driver(self) -> bool:
        """Install ADB USB driver"""
        inf_path = self.drivers_dir / 'adb' / 'android_winusb.inf'
        if not inf_path.exists():
            log.warning("ADB driver INF not found")
            return False
        return self._run_pnputil(str(inf_path)) or self._run_devcon(str(inf_path))

    def install_qualcomm_driver(self) -> bool:
        """Install Qualcomm QDLoader/EDL driver"""
        inf_path = self.drivers_dir / 'qualcomm' / 'qcser.inf'
        if not inf_path.exists():
            log.warning("Qualcomm driver INF not found")
            return False
        
        # Coba install
        if not self._run_pnputil(str(inf_path)):
            return self._run_devcon(str(inf_path))
        return True

    def install_mtk_driver(self) -> bool:
        """Install MediaTek USB VCOM driver"""
        inf_path = self.drivers_dir / 'mtk' / 'mtk_usb.inf'
        if not inf_path.exists():
            log.warning("MTK driver INF not found")
            return False
        return self._run_pnputil(str(inf_path)) or self._run_devcon(str(inf_path))

    def install_winusb_driver(self) -> bool:
        """Install WinUSB driver (for libusb compatibility)"""
        inf_path = self.drivers_dir / 'winusb' / 'winusb.inf'
        if not inf_path.exists():
            log.warning("WinUSB driver INF not found")
            return False
        return self._run_pnputil(str(inf_path)) or self._run_devcon(str(inf_path))

    def install_all(self) -> bool:
        """Install semua driver yang tersedia"""
        if not self.is_admin:
            log.error("Administrator privileges required!")
            return False
        
        log.info("Installing all Windows drivers...")
        success = True
        
        drivers = [
            ('ADB', self.install_adb_driver),
            ('Qualcomm', self.install_qualcomm_driver),
            ('MediaTek', self.install_mtk_driver),
            ('WinUSB', self.install_winusb_driver)
        ]
        
        for name, func in drivers:
            log.info(f"Installing {name} driver...")
            if func():
                log.success(f"{name} driver installed")
            else:
                log.warning(f"{name} driver installation failed")
                success = False
        
        return success

    def enable_test_signing(self) -> bool:
        """Enable test signing mode untuk driver unsigned (Windows 10/11)"""
        log.warning("Enabling test signing mode (requires restart)")
        try:
            cmd = ['bcdedit', '/set', 'testsigning', 'on']
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                log.success("Test signing enabled. Restart to apply.")
                return True
            else:
                log.error(f"Failed to enable test signing: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Error enabling test signing: {e}")
            return False

    def disable_driver_signature_enforcement(self) -> bool:
        """Disable driver signature enforcement (temporary)"""
        log.warning("Disabling driver signature enforcement")
        try:
            cmd = ['bcdedit', '/set', 'nointegritychecks', 'on']
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                log.success("Driver signature enforcement disabled. Restart to apply.")
                return True
            else:
                log.error(f"Failed to disable: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Error: {e}")
            return False