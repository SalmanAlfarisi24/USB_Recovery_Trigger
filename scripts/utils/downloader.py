#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Downloader Module - versi stabil
Mengunduh platform-tools dari Google, ekstrak menggunakan zipfile bawaan Python.
"""

import os
import sys
import platform
import subprocess
import zipfile
import shutil
from pathlib import Path
from typing import Optional

try:
    import requests
except ImportError:
    print("[ERROR] requests not installed. Run: pip install requests")
    sys.exit(1)

from utils.logger import Logger

log = Logger()

class Downloader:
    def __init__(self):
        self.os_name = platform.system()
        self.arch = platform.machine()
        if self.arch in ['AMD64', 'x86_64']:
            self.arch = 'x86_64'
        else:
            self.arch = 'x86'
        
        # URL platform-tools dari Google (format zip)
        self.base_url = "https://dl.google.com/android/repository"
        self.filename = {
            'Windows': 'platform-tools-latest-windows.zip',
            'Linux': 'platform-tools-latest-linux.zip',
            'Darwin': 'platform-tools-latest-darwin.zip'
        }.get(self.os_name)

    def download_adb(self, target_dir: Path) -> bool:
        """Download dan ekstrak platform-tools ke target_dir"""
        if not self.filename:
            log.error(f"Unsupported OS: {self.os_name}")
            return False

        target_dir.mkdir(parents=True, exist_ok=True)
        zip_path = target_dir / self.filename
        url = f"{self.base_url}/{self.filename}"

        # Hapus file zip lama jika ada
        if zip_path.exists():
            zip_path.unlink()

        # Download
        log.info(f"Downloading ADB tools from {url}")
        try:
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()
            total = int(response.headers.get('content-length', 0))
            downloaded = 0
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total > 0:
                        pct = int((downloaded / total) * 100)
                        log.progress(pct, 100, "Downloading")
            log.success("Download complete")
        except Exception as e:
            log.error(f"Download failed: {e}")
            return False

        # Ekstrak
        log.info("Extracting...")
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                # Ekstrak semua ke target_dir
                zf.extractall(target_dir)
            
            # Cari folder platform-tools yang diekstrak
            extracted_dir = target_dir / 'platform-tools'
            if extracted_dir.exists():
                # Pindahkan isinya ke target_dir
                for item in extracted_dir.iterdir():
                    dest = target_dir / item.name
                    if dest.exists():
                        if dest.is_dir():
                            shutil.rmtree(dest)
                        else:
                            dest.unlink()
                    shutil.move(str(item), str(dest))
                shutil.rmtree(extracted_dir)
            
            # Set executable permission untuk Linux/macOS
            if self.os_name != 'Windows':
                for tool in ['adb', 'fastboot']:
                    tool_path = target_dir / tool
                    if tool_path.exists():
                        tool_path.chmod(0o755)

            # Hapus zip
            zip_path.unlink()
            log.success("ADB tools extracted successfully")
            return True
        except Exception as e:
            log.error(f"Extraction failed: {e}")
            return False