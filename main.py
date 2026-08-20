#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
USB Recovery Trigger - Main Entry Point
Versi: 1.0.1
Fungsi: Deteksi HP via USB, install driver otomatis, kirim trigger reset/boot.
"""

import sys
import os
import json
import time
import platform
from pathlib import Path

# Tambahkan path scripts/ ke sys.path biar import modul internal gampang
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

# Import modul internal
from core.scanner import USBScanner
from core.trigger import TriggerManager
from core.installer import DriverInstaller
from utils.logger import Logger
from utils.downloader import Downloader
from utils.backend_setup import BackendInstaller  # <-- tambahan baru

# Inisialisasi logger
log = Logger()

# --- Konfigurasi ---
CONFIG_DIR = Path(__file__).parent / 'config'
VENDOR_MAP_FILE = CONFIG_DIR / 'vendor_map.json'
DRIVERS_DIR = Path(__file__).parent / 'drivers'
POLL_INTERVAL = 3  # detik antar scan
MAX_RETRY = 3      # percobaan trigger sebelum lanjut polling

class MainApp:
    def __init__(self):
        self.scanner = USBScanner()
        self.trigger = TriggerManager()
        self.installer = DriverInstaller()
        self.backend_installer = BackendInstaller()  # <-- tambahan
        self.vendor_map = self._load_vendor_map()
        self.detected_device = None
        self.retry_count = 0

    def _load_vendor_map(self):
        """Muat database vendor dari file JSON"""
        try:
            with open(VENDOR_MAP_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            log.info(f"Vendor map loaded: {len(data)} entries")
            return data
        except FileNotFoundError:
            log.error(f"Vendor map not found: {VENDOR_MAP_FILE}")
            log.warning("Using fallback vendor map (Qualcomm, MTK, Samsung only)")
            # Fallback minimal
            return {
                "05C6": {"chipset": "Qualcomm", "trigger": "edl_reset"},
                "0E8D": {"chipset": "MediaTek", "trigger": "mtk_serial_reset"},
                "04E8": {"chipset": "Samsung", "trigger": "fastboot_reboot"},
                "18D1": {"chipset": "Google", "trigger": "fastboot_reboot"}
            }
        except json.JSONDecodeError:
            log.error("Vendor map corrupted! Using fallback.")
            return {}

    def _check_admin(self):
        """Cek apakah proses berjalan dengan hak admin/root"""
        if platform.system() == 'Windows':
            try:
                return os.getuid() == 0  # Windows tidak punya getuid, tapi kita cek via ctypes
            except AttributeError:
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
        else:
            return os.geteuid() == 0

    def _install_drivers(self):
        """Install driver yang diperlukan sebelum scanning"""
        log.info("Memeriksa dan menginstall driver...")
        result = self.installer.install_all()
        if result:
            log.success("Driver installation complete.")
        else:
            log.warning("Beberapa driver mungkin gagal install, tapi tool tetap lanjut.")

    def _ensure_adb_tools(self):
        """Pastikan ADB & Fastboot tersedia di drivers/adb/"""
        adb_path = DRIVERS_DIR / 'adb' / ('adb.exe' if platform.system() == 'Windows' else 'adb')
        if not adb_path.exists():
            log.info("ADB tools not found, downloading...")
            downloader = Downloader()
            downloader.download_adb(DRIVERS_DIR / 'adb')
        else:
            log.info("ADB tools already present.")

    def _install_backend(self):
        """Install libusb/WinUSB backend buat PyUSB"""
        log.info("Memeriksa dan menginstall USB backend...")
        result = self.backend_installer.install_all()
        if result:
            log.success("USB backend installation complete.")
        else:
            log.warning("Backend installation failed, tool mungkin tetap jalan.")

    def _detect_device(self):
        """Scan USB dan deteksi HP berdasarkan vendor_map"""
        devices = self.scanner.scan()
        if not devices:
            return None

        # Cari device yang VID-nya ada di vendor_map
        for dev in devices:
            vid = dev.get('idVendor', '').upper()
            if vid in self.vendor_map:
                dev['chipset'] = self.vendor_map[vid]['chipset']
                dev['trigger'] = self.vendor_map[vid]['trigger']
                log.info(f"Device detected: VID={vid}, Chipset={dev['chipset']}")
                return dev
        return None

    def _trigger_reboot(self, device):
        """Kirim perintah reset/boot ke device"""
        chipset = device.get('chipset', 'unknown')
        trigger_cmd = device.get('trigger', 'fastboot_reboot')

        log.info(f"Triggering reboot for {chipset} using {trigger_cmd}...")
        success = self.trigger.execute(device, trigger_cmd)

        if success:
            log.success(f"Trigger sent successfully! Device should reboot now.")
            self.retry_count = 0
            return True
        else:
            log.warning(f"Trigger failed for {chipset}, retrying...")
            self.retry_count += 1
            return False

    def _poll_loop(self):
        """Loop utama: polling USB sampai device terdeteksi dan berhasil di-trigger"""
        log.info("Starting polling loop... Press Ctrl+C to stop.")
        log.info(f"Poll interval: {POLL_INTERVAL} seconds")

        while True:
            try:
                # Cek admin setiap loop (buat jaga-jaga)
                if not self._check_admin():
                    log.error("Administrator/root privileges required! Exiting.")
                    sys.exit(1)

                # Scan USB
                log.info("Scanning USB ports...")
                device = self._detect_device()

                if device:
                    log.info(f"Device found: {device}")
                    # Coba trigger
                    if self._trigger_reboot(device):
                        log.success("Device rebooted! Exiting polling.")
                        break
                    else:
                        if self.retry_count >= MAX_RETRY:
                            log.warning(f"Max retry ({MAX_RETRY}) reached. Waiting for device reconnection...")
                            self.retry_count = 0
                            # Tunggu lebih lama, mungkin device perlu disconnect/connect ulang
                            time.sleep(POLL_INTERVAL * 5)
                        else:
                            time.sleep(POLL_INTERVAL)
                else:
                    log.info("No compatible device detected. Waiting...")
                    time.sleep(POLL_INTERVAL)

            except KeyboardInterrupt:
                log.info("Polling stopped by user.")
                break
            except Exception as e:
                log.error(f"Unexpected error: {e}")
                time.sleep(POLL_INTERVAL * 2)

    def run(self):
        """Main entry"""
        log.info("=== USB Recovery Trigger v1.0.1 ===")
        log.info(f"OS: {platform.system()} {platform.release()}")

        # Cek admin
        if not self._check_admin():
            log.error("This tool requires administrator/root privileges!")
            log.error("Please run as Administrator (Windows) or with sudo (Linux/macOS).")
            sys.exit(1)
        log.success("Admin/root privileges confirmed.")

        # Install USB backend (libusb/WinUSB) - TAMBAHAN
        # self._install_backend()

        # Install drivers
        self._install_drivers()

        # Ensure ADB tools
        self._ensure_adb_tools()

        # Start polling
        self._poll_loop()

        log.info("Tool finished. Goodbye!")

if __name__ == "__main__":
    app = MainApp()
    app.run()