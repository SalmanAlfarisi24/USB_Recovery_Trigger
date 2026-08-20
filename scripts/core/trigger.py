#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Trigger Manager Module
"""

import os
import sys
import subprocess
import time
import platform
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.logger import Logger
from core.scanner import USBScanner

log = Logger()

class TriggerManager:
    def __init__(self):
        self.scanner = USBScanner()
        # Ambil path dari scanner (biar konsisten)
        self.adb_path = self.scanner.adb_path
        self.fastboot_path = self.scanner.fastboot_path

    def _run_adb(self, args: list) -> bool:
        cmd = [str(self.adb_path)] + args
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                log.info(f"ADB success: {' '.join(cmd)}")
                return True
            else:
                log.warning(f"ADB failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"ADB error: {e}")
            return False

    def _run_fastboot(self, args: list) -> bool:
        cmd = [str(self.fastboot_path)] + args
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                log.info(f"Fastboot success: {' '.join(cmd)}")
                return True
            else:
                log.warning(f"Fastboot failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Fastboot error: {e}")
            return False

    def _adb_reboot(self, device_info: dict) -> bool:
        serial = device_info.get('serial')
        if serial:
            return self._run_adb(['-s', serial, 'reboot'])
        return self._run_adb(['reboot'])

    def _fastboot_reboot(self, device_info: dict) -> bool:
        serial = device_info.get('serial')
        if serial:
            return self._run_fastboot(['-s', serial, 'reboot'])
        return self._run_fastboot(['reboot'])

    def _edl_reset(self, device_info: dict) -> bool:
        log.warning("EDL reset skipped (PyUSB not used)")
        return False

    def _mtk_serial_reset(self, device_info: dict) -> bool:
        log.warning("MTK serial reset skipped")
        return False

    def _generic_reset(self, device_info: dict) -> bool:
        serial = device_info.get('serial')
        if serial:
            if self._run_adb(['-s', serial, 'reboot']):
                return True
            if self._run_fastboot(['-s', serial, 'reboot']):
                return True
        return False

    def execute(self, device_info: dict, trigger_cmd: str) -> bool:
        log.info(f"Executing trigger: {trigger_cmd}")
        trigger_map = {
            'adb_reboot': self._adb_reboot,
            'fastboot_reboot': self._fastboot_reboot,
            'edl_reset': self._edl_reset,
            'mtk_serial_reset': self._mtk_serial_reset,
        }
        method = trigger_map.get(trigger_cmd, self._generic_reset)
        result = method(device_info)
        if result:
            log.success(f"Trigger {trigger_cmd} succeeded")
        else:
            log.warning(f"Trigger {trigger_cmd} failed, trying generic reset")
            result = self._generic_reset(device_info)
            if result:
                log.success("Generic reset succeeded")
            else:
                log.error("All triggers failed")
        return result