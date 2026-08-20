#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Backend Setup Module
Menginstall libusb/WinUSB backend untuk PyUSB di Windows.
"""

import os
import sys
import platform
import subprocess
import shutil
import urllib.request
import zipfile
from pathlib import Path
from utils.logger import Logger

log = Logger()

class BackendInstaller:
    def __init__(self):
        self.os_name = platform.system()
        self.lib_dir = Path(__file__).parent.parent.parent / 'lib'
        self.lib_dir.mkdir(exist_ok=True)

    def install_libusb_windows(self) -> bool:
        """Download dan install libusb untuk Windows"""
        log.info("Installing libusb for Windows...")
        
        # Download libusb prebuilt binaries
        url = "https://github.com/libusb/libusb/releases/download/v1.0.26/libusb-1.0.26.7z"
        zip_path = self.lib_dir / 'libusb.7z'
        
        try:
            # Download
            log.info(f"Downloading libusb from {url}")
            urllib.request.urlretrieve(url, zip_path)
            log.success("Download complete")
            
            # Ekstrak (butuh 7zip atau fallback)
            import subprocess
            try:
                # Coba gunakan 7zip jika ada
                subprocess.run(['7z', 'x', str(zip_path), f'-o{self.lib_dir}'], check=True)
            except:
                # Fallback: gunakan zipfile (tapi 7z tidak support .7z)
                log.error("Cannot extract .7z, please install 7zip manually")
                return False
            
            # Copy dll ke system32 atau folder project
            dll_path = self.lib_dir / 'libusb-1.0.26' / 'VS' / 'dll' / 'libusb-1.0.dll'
            if dll_path.exists():
                dest = self.lib_dir / 'libusb-1.0.dll'
                shutil.copy(dll_path, dest)
                log.success(f"libusb.dll copied to {dest}")
                
                # Copy ke System32 agar terdeteksi
                sys32 = Path('C:/Windows/System32')
                try:
                    shutil.copy(dll_path, sys32 / 'libusb-1.0.dll')
                    log.success("libusb.dll copied to System32")
                except:
                    log.warning("Could not copy to System32, run as admin")
                return True
            else:
                log.error("libusb.dll not found after extraction")
                return False
        except Exception as e:
            log.error(f"Failed to install libusb: {e}")
            return False

    def install_winusb(self) -> bool:
        """Install WinUSB driver untuk device tertentu (via devcon)"""
        log.info("Installing WinUSB driver...")
        # Coba install menggunakan Zadig CLI (jika tersedia)
        zadig_path = self.lib_dir / 'tools' / 'zadig.exe'
        if not zadig_path.exists():
            log.warning("zadig.exe not found, skipping WinUSB install")
            return False
        
        try:
            cmd = [str(zadig_path), '/install', '/guid', '{F72FE0D4-CBCB-407D-8814-9ED673D0DD6B}']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success("WinUSB installed via Zadig")
                return True
            else:
                log.warning(f"Zadig install failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Zadig error: {e}")
            return False

    def install_all(self) -> bool:
        """Install semua backend yang diperlukan"""
        if self.os_name != 'Windows':
            log.info("Linux/macOS usually have libusb preinstalled")
            return True
        
        success = True
        if not self.install_libusb_windows():
            log.warning("libusb installation failed, trying WinUSB...")
            if not self.install_winusb():
                success = False
        return success