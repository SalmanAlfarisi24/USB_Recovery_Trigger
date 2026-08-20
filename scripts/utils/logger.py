#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Logger Module
Menyediakan log berwarna untuk terminal dengan level INFO, SUCCESS, WARNING, ERROR.
Menggunakan colorama untuk cross-platform color support.
"""

import sys
import time
from datetime import datetime

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
except ImportError:
    # Fallback jika colorama tidak ada (tapi sudah di requirements)
    class Fore:
        RED = ''; GREEN = ''; YELLOW = ''; BLUE = ''; CYAN = ''; MAGENTA = ''; WHITE = ''; RESET = ''
    class Back:
        RED = ''; GREEN = ''; YELLOW = ''; BLUE = ''; CYAN = ''; MAGENTA = ''; WHITE = ''; RESET = ''
    class Style:
        BRIGHT = ''; DIM = ''; NORMAL = ''; RESET_ALL = ''

class Logger:
    def __init__(self):
        self.start_time = time.time()

    def _timestamp(self) -> str:
        """Return formatted timestamp"""
        return datetime.now().strftime('%H:%M:%S.%f')[:-3]

    def _log(self, level: str, color: str, message: str):
        """Internal log method dengan format [LEVEL] timestamp - message"""
        timestamp = self._timestamp()
        level_padded = f"[{level:>7}]"
        print(f"{color}{level_padded} {timestamp} - {message}{Style.RESET_ALL}")

    def info(self, message: str):
        """Log info level (biru)"""
        self._log('INFO', Fore.CYAN, message)

    def success(self, message: str):
        """Log success level (hijau)"""
        self._log('SUCCESS', Fore.GREEN, message)

    def warning(self, message: str):
        """Log warning level (kuning)"""
        self._log('WARNING', Fore.YELLOW, message)

    def error(self, message: str):
        """Log error level (merah)"""
        self._log('ERROR', Fore.RED, message)

    def debug(self, message: str):
        """Log debug level (ungu) - hanya untuk development"""
        self._log('DEBUG', Fore.MAGENTA, message)

    def header(self, message: str):
        """Header dengan background biru dan teks putih"""
        border = '=' * 60
        print(Fore.WHITE + Back.BLUE + f" {message} " + Style.RESET_ALL)
        print(Fore.BLUE + border + Style.RESET_ALL)

    def progress(self, current: int, total: int, prefix: str = ''):
        """Tampilkan progress bar sederhana"""
        bar_len = 40
        filled = int(bar_len * current / total)
        bar = '█' * filled + '░' * (bar_len - filled)
        percent = 100 * current / total
        print(f"\r{Fore.CYAN}{prefix} [{bar}] {percent:.1f}%{Style.RESET_ALL}", end='')
        if current == total:
            print()