#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Linux Platform Installer
Mengkonfigurasi driver dan udev rules untuk akses USB di Linux.
Support: Ubuntu/Debian, Fedora/RHEL, Arch, openSUSE.
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path
from typing import Optional

# Tambahkan path parent
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.logger import Logger

log = Logger()

class LinuxInstaller:
    def __init__(self):
        self.dist = self._detect_distro()
        self.is_root = os.geteuid() == 0
        self.udev_rules_dir = Path('/etc/udev/rules.d/')
        self.rules_file = self.udev_rules_dir / '51-android.rules'

    def _detect_distro(self) -> str:
        """Deteksi distribusi Linux"""
        if os.path.exists('/etc/debian_version'):
            return 'debian'
        elif os.path.exists('/etc/fedora-release'):
            return 'fedora'
        elif os.path.exists('/etc/arch-release'):
            return 'arch'
        elif os.path.exists('/etc/opensuse-release'):
            return 'opensuse'
        elif os.path.exists('/etc/redhat-release'):
            return 'rhel'
        else:
            return 'unknown'

    def _get_package_manager(self) -> tuple:
        """Return (package_manager, install_cmd, update_cmd)"""
        if self.dist == 'debian':
            return ('apt', 'apt-get install -y', 'apt-get update')
        elif self.dist == 'fedora' or self.dist == 'rhel':
            return ('dnf', 'dnf install -y', 'dnf check-update')
        elif self.dist == 'arch':
            return ('pacman', 'pacman -S --noconfirm', 'pacman -Sy')
        elif self.dist == 'opensuse':
            return ('zypper', 'zypper install -y', 'zypper refresh')
        else:
            return ('unknown', '', '')

    def install_udev_rules(self) -> bool:
        """Install udev rules untuk akses USB devices"""
        if not self.is_root:
            log.error("Root privileges required for udev rules")
            return False

        log.info("Installing udev rules...")
        
        # Konten udev rules (semua vendor populer)
        rules_content = """# USB Recovery Trigger - Android/Phone Vendor Rules
# Qualcomm
SUBSYSTEM=="usb", ATTR{idVendor}=="05c6", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="05c6", ATTR{idProduct}=="9008", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# MediaTek
SUBSYSTEM=="usb", ATTR{idVendor}=="0e8d", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="0e8d", ATTR{idProduct}=="2000", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Samsung
SUBSYSTEM=="usb", ATTR{idVendor}=="04e8", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Google (Nexus/Pixel)
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", ATTR{idProduct}=="4ee1", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Huawei
SUBSYSTEM=="usb", ATTR{idVendor}=="12d1", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Xiaomi
SUBSYSTEM=="usb", ATTR{idVendor}=="2717", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="2b4c", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# OnePlus
SUBSYSTEM=="usb", ATTR{idVendor}=="2c86", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="1ebf", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Sony
SUBSYSTEM=="usb", ATTR{idVendor}=="0fce", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Oppo / Realme / Vivo
SUBSYSTEM=="usb", ATTR{idVendor}=="22d9", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="2d95", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="3318", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Asus
SUBSYSTEM=="usb", ATTR{idVendor}=="0b05", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Lenovo
SUBSYSTEM=="usb", ATTR{idVendor}=="17ef", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Motorola
SUBSYSTEM=="usb", ATTR{idVendor}=="22b8", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# HTC
SUBSYSTEM=="usb", ATTR{idVendor}=="0bb4", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# LG
SUBSYSTEM=="usb", ATTR{idVendor}=="1004", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Generic: allow all USB devices with vendor ID matching phone patterns
SUBSYSTEM=="usb", ATTRS{manufacturer}=="*Qualcomm*", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{manufacturer}=="*MediaTek*", MODE="0666", GROUP="plugdev", TAG+="uaccess"
"""
        try:
            with open(self.rules_file, 'w') as f:
                f.write(rules_content)
            log.success(f"Udev rules written to {self.rules_file}")
            
            # Reload udev
            subprocess.run(['udevadm', 'control', '--reload-rules'], check=True)
            subprocess.run(['udevadm', 'trigger'], check=True)
            log.success("Udev rules reloaded")
            return True
        except Exception as e:
            log.error(f"Failed to install udev rules: {e}")
            return False

    def install_packages(self) -> bool:
        """Install packages yang diperlukan via package manager"""
        if self.dist == 'unknown':
            log.warning("Unknown distro, skipping package install")
            return False

        log.info(f"Installing packages for {self.dist}...")
        pkg_mgr, install_cmd, update_cmd = self._get_package_manager()
        
        # Paket yang dibutuhkan
        packages = {
            'debian': ['android-tools-adb', 'android-tools-fastboot', 'libusb-1.0-0-dev', 'libudev-dev'],
            'fedora': ['android-tools', 'libusb-devel', 'systemd-devel'],
            'rhel': ['android-tools', 'libusb-devel'],
            'arch': ['android-tools', 'libusb', 'systemd-libs'],
            'opensuse': ['android-tools', 'libusb-1_0-devel', 'systemd-devel']
        }
        
        pkg_list = packages.get(self.dist, [])
        if not pkg_list:
            log.warning(f"No package list for {self.dist}")
            return False
        
        try:
            # Update repo (jika ada)
            if update_cmd:
                subprocess.run(update_cmd.split(), check=False, timeout=30)
            
            # Install packages
            full_cmd = f"{install_cmd} {' '.join(pkg_list)}"
            result = subprocess.run(full_cmd, shell=True, capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                log.success(f"Packages installed: {', '.join(pkg_list)}")
                return True
            else:
                log.warning(f"Package install failed: {result.stderr}")
                return False
        except Exception as e:
            log.error(f"Package install error: {e}")
            return False

    def add_user_to_groups(self, username: Optional[str] = None) -> bool:
        """Tambahkan user ke group plugdev dan dialout untuk akses USB/serial"""
        if not self.is_root:
            log.error("Root required to add user to groups")
            return False
        
        if username is None:
            username = os.environ.get('SUDO_USER') or os.environ.get('USER')
        
        if not username:
            log.warning("No username found")
            return False
        
        log.info(f"Adding user {username} to plugdev, dialout groups...")
        try:
            for group in ['plugdev', 'dialout']:
                subprocess.run(['usermod', '-aG', group, username], check=True)
            log.success(f"User {username} added to groups (relogin required)")
            return True
        except Exception as e:
            log.error(f"Failed to add user to groups: {e}")
            return False

    def configure_modprobe(self) -> bool:
        """Load kernel modules yang diperlukan"""
        modules = ['usbserial', 'qt2', 'usb-storage']
        log.info("Loading kernel modules...")
        success = True
        for mod in modules:
            try:
                subprocess.run(['modprobe', mod], check=True, capture_output=True)
                log.info(f"Module {mod} loaded")
            except:
                log.warning(f"Module {mod} not available")
                success = False
        return success

    def install_all(self) -> bool:
        """Install semua konfigurasi Linux"""
        if not self.is_root:
            log.error("Root privileges required!")
            return False
        
        log.info("=== Linux Driver Setup ===")
        log.info(f"Distro: {self.dist}")
        
        success = True
        
        # Install udev rules
        if not self.install_udev_rules():
            success = False
        
        # Configure modprobe
        if not self.configure_modprobe():
            log.warning("Modprobe config incomplete")
        
        # Install packages
        if not self.install_packages():
            log.warning("Package installation failed, may need manual install")
        
        # Add user to groups
        if not self.add_user_to_groups():
            log.warning("User group addition failed")
        
        if success:
            log.success("Linux driver setup complete!")
        else:
            log.warning("Linux driver setup partially complete")
        
        return success