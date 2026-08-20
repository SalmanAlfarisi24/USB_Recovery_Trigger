#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
macOS Platform Installer
Mengkonfigurasi driver dan system extensions untuk macOS.
Support: Homebrew, System Extension approval, kext loading.
"""

import os
import sys
import subprocess
import shutil
import plistlib
from pathlib import Path
from typing import Optional

# Tambahkan path parent
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.logger import Logger

log = Logger()

class MacInstaller:
    def __init__(self):
        self.is_root = os.geteuid() == 0
        self.has_brew = shutil.which('brew') is not None

    def _run_brew(self, args: list) -> bool:
        """Jalankan perintah Homebrew"""
        if not self.has_brew:
            log.error("Homebrew not installed! Install from https://brew.sh")
            return False
        
        cmd = ['brew'] + args
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                log.success(f"brew {' '.join(args)} succeeded")
                return True
            else:
                log.warning(f"brew failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"brew error: {e}")
            return False

    def install_homebrew(self) -> bool:
        """Install Homebrew jika belum ada"""
        if self.has_brew:
            log.info("Homebrew already installed")
            return True
        
        log.info("Installing Homebrew...")
        try:
            # Homebrew install script
            cmd = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                log.success("Homebrew installed")
                self.has_brew = True
                return True
            else:
                log.error(f"Homebrew install failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Homebrew install error: {e}")
            return False

    def install_packages(self) -> bool:
        """Install packages via Homebrew"""
        if not self.has_brew:
            return False
        
        log.info("Installing packages via Homebrew...")
        packages = ['libusb', 'android-platform-tools', 'coreutils']
        
        # Update brew
        self._run_brew(['update'])
        
        success = True
        for pkg in packages:
            if not self._run_brew(['install', pkg]):
                success = False
        
        if success:
            log.success("Packages installed successfully")
        else:
            log.warning("Some packages failed to install")
        return success

    def load_kext(self, kext_name: str) -> bool:
        """Load kernel extension"""
        if not self.is_root:
            log.error("Root required to load kext")
            return False
        
        log.info(f"Loading kext: {kext_name}")
        try:
            cmd = ['kextload', '-b', kext_name]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success(f"Kext {kext_name} loaded")
                return True
            else:
                log.warning(f"Kext load failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Kext load error: {e}")
            return False

    def unload_kext(self, kext_name: str) -> bool:
        """Unload kernel extension"""
        if not self.is_root:
            log.error("Root required to unload kext")
            return False
        
        log.info(f"Unloading kext: {kext_name}")
        try:
            cmd = ['kextunload', '-b', kext_name]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                log.success(f"Kext {kext_name} unloaded")
                return True
            else:
                log.warning(f"Kext unload failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Kext unload error: {e}")
            return False

    def configure_system_extensions(self) -> bool:
        """Konfigurasi system extensions approval untuk USB devices"""
        log.info("Configuring system extensions...")
        
        # Cek status System Integrity Protection
        try:
            result = subprocess.run(['csrutil', 'status'], capture_output=True, text=True)
            if 'enabled' in result.stdout.lower():
                log.warning("SIP is enabled. Some drivers may not load.")
                log.warning("Consider disabling SIP temporarily: boot to recovery and run 'csrutil disable'")
        except:
            pass
        
        # Rekomendasi untuk user
        log.info("Steps to approve system extensions:")
        log.info("1. Go to System Settings → Privacy & Security")
        log.info("2. Look for 'System software' or 'Developer Tools'")
        log.info("3. Allow 'libusb' and 'Android' extensions")
        log.info("4. Restart if prompted")
        
        return True

    def install_brew_cask(self) -> bool:
        """Install additional tools via brew cask"""
        if not self.has_brew:
            return False
        
        log.info("Installing additional tools via brew cask...")
        packages = ['android-file-transfer', 'android-studio']  # Optional
        
        for pkg in packages:
            self._run_brew(['cask', 'install', pkg])
        
        return True

    def setup_udev_equivalent(self) -> bool:
        """Setup IOKit rules untuk USB (setara udev di macOS)"""
        log.info("Setting up IOKit USB rules...")
        
        # Buat plist untuk USB device rules
        rules_dir = Path('/Library/LaunchDaemons')
        rules_dir.mkdir(parents=True, exist_ok=True)
        
        plist_content = {
            'Label': 'com.usbrecovery.trigger',
            'ProgramArguments': [
                '/usr/bin/log', 'stream', '--predicate',
                'subsystem == "com.apple.iokit" AND process == "kernel" AND (message contains "USB" OR message contains "device")'
            ],
            'RunAtLoad': True,
            'KeepAlive': True
        }
        
        plist_path = rules_dir / 'com.usbrecovery.trigger.plist'
        try:
            with open(plist_path, 'wb') as f:
                plistlib.dump(plist_content, f)
            log.success(f"LaunchDaemon plist created: {plist_path}")
            
            # Load launch daemon
            subprocess.run(['launchctl', 'load', str(plist_path)], check=False)
            return True
        except Exception as e:
            log.error(f"Failed to create plist: {e}")
            return False

    def install_all(self) -> bool:
        """Install semua konfigurasi macOS"""
        log.info("=== macOS Driver Setup ===")
        
        success = True
        
        # Install Homebrew
        if not self.install_homebrew():
            log.warning("Homebrew installation failed")
            success = False
        
        # Install packages
        if not self.install_packages():
            log.warning("Package installation failed")
            success = False
        
        # Configure system extensions
        if not self.configure_system_extensions():
            log.warning("System extension configuration failed")
            success = False
        
        # Setup IOKit rules
        if not self.setup_udev_equivalent():
            log.warning("IOKit rules setup failed")
            success = False
        
        # Install optional tools
        self.install_brew_cask()
        
        if success:
            log.success("macOS driver setup complete!")
            log.info("Please allow system extensions in Privacy & Security")
            log.info("You may need to restart your Mac")
        else:
            log.warning("macOS driver setup partially complete")
        
        return success