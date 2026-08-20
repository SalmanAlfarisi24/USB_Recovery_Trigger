#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Platforms package for USB Recovery Trigger.
Menyediakan installer spesifik untuk Windows, Linux, dan macOS.
"""

from .windows_install import WindowsInstaller
from .linux_install import LinuxInstaller
from .mac_install import MacInstaller

__all__ = ['WindowsInstaller', 'LinuxInstaller', 'MacInstaller']
__version__ = '1.0.0'