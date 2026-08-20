#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
USB Scanner Module (ADB/Fastboot based)
Mencari ADB/Fastboot di multiple lokasi: drivers/adb, drivers/driver copy, PATH.
"""

import sys
import platform
import subprocess
from pathlib import Path
from typing import List, Dict, Optional

from utils.logger import Logger

log = Logger()

class USBScanner:
    """Scanner menggunakan ADB dan Fastboot untuk deteksi HP"""

    def __init__(self):
        self.devices = []
        self.adb_path = self._get_tool_path('adb')
        self.fastboot_path = self._get_tool_path('fastboot')
        log.info(f"ADB path: {self.adb_path}")
        log.info(f"Fastboot path: {self.fastboot_path}")

    def _get_tool_path(self, tool_name: str) -> Path:
        """
        Cari ADB/Fastboot di multiple lokasi:
        1. drivers/adb/
        2. drivers/driver copy/
        3. PATH system
        """
        base_dir = Path(__file__).parent.parent.parent
        ext = '.exe' if platform.system() == 'Windows' else ''
        locations = [
            base_dir / 'drivers' / 'adb' / f'{tool_name}{ext}',
            base_dir / 'drivers' / 'driver copy' / f'{tool_name}{ext}',
            Path(tool_name)  # fallback ke PATH
        ]
        
        for loc in locations:
            if loc.exists():
                log.info(f"Found {tool_name} at: {loc}")
                return loc
        
        log.warning(f"{tool_name} not found in any location, using PATH fallback")
        return Path(tool_name)

    def _run_adb(self, args: list):
        """Jalankan perintah ADB"""
        cmd = [str(self.adb_path)] + args
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except Exception as e:
            log.error(f"ADB error: {e}")
            return None

    def _run_fastboot(self, args: list):
        """Jalankan perintah Fastboot"""
        cmd = [str(self.fastboot_path)] + args
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except Exception as e:
            log.error(f"Fastboot error: {e}")
            return None

    def scan(self) -> List[Dict]:
        """Scan perangkat via ADB dan Fastboot"""
        found = []

        # 1. Scan via ADB
        result = self._run_adb(['devices'])
        if result and result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            for line in lines[1:]:
                parts = line.strip().split()
                if len(parts) >= 2 and parts[1] == 'device':
                    serial = parts[0]
                    found.append({
                        'idVendor': 'ADB',
                        'idProduct': '0000',
                        'serial': serial,
                        'mode': 'adb',
                        'chipset': 'Android',
                        'trigger': 'adb_reboot',
                        'device': None
                    })
                    log.info(f"ADB device found: {serial}")

        # 2. Scan via Fastboot
        result = self._run_fastboot(['devices'])
        if result and result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 2 and parts[1] == 'fastboot':
                    serial = parts[0]
                    found.append({
                        'idVendor': 'FASTBOOT',
                        'idProduct': '0000',
                        'serial': serial,
                        'mode': 'fastboot',
                        'chipset': 'Android',
                        'trigger': 'fastboot_reboot',
                        'device': None
                    })
                    log.info(f"Fastboot device found: {serial}")

        self.devices = found
        return found

    def get_device_by_vid(self, vid: str) -> Optional[Dict]:
        return None

    def get_device_by_vid_pid(self, vid: str, pid: str) -> Optional[Dict]:
        return None

    def reset_device(self, device_info: Dict) -> bool:
        return False