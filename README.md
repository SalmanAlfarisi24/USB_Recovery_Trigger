# 🔌 USB Recovery Trigger

```
 _   _ ____  ____    ____             _
| | | / ___|| __ )  |  _ \ ___  ___ _ __ ___  ___ _ __
| | | \___ \|  _ \  | |_) / _ \/ __| '__/ _ \/ _ \ '_ \
| |_| |___) | |_) | |  _ <  __/ (__| | |  __/  __/ | | |
 \___/|____/|____/  |_| \_\___|\___|_|  \___|\___|_| |_|
  USB Recovery Trigger · v1.0.1
```

**Revive a phone with a broken or dead physical button — without opening it.**

Plug your phone into a laptop over USB. The tool detects the chipset automatically, installs the matching driver, and sends the right reset/reboot trigger so the phone powers back on. No case-opening, no tweezers, no prayers.

---

## ✨ Features

- **🔍 Auto chipset detection** — matches Vendor ID / Product ID against `config/vendor_map.json`
- **🧩 Automatic driver installation** — bundled drivers for Windows, Linux & macOS, no external downloads (except official Google ADB/Fastboot)
- **⚡ Hardware-level trigger** — sends chipset-specific reset commands via ADB / Fastboot
- **🔁 Resilient polling loop** — rescans every 3s and auto-retries the trigger up to 3×
- **🖥️ Cross-platform** — works on Windows, Linux & macOS
- **📝 Colorized logging** — `[INFO]`, `[SUCCESS]`, `[WARNING]`, `[ERROR]` + auto-saved to `logs/`

## 🧠 How it works

1. The tool scans every connected USB port.
2. It matches the phone's VID/PID against the vendor database in `config/vendor_map.json`.
3. Once a supported device is found (dead, fastboot, or ADB mode), it sends the matching reboot trigger.
4. The phone reboots on its own — no physical button needed.

## 📱 Supported chipsets

| Vendor | Trigger |
|---|---|
| Qualcomm | EDL reset *(in development)* |
| MediaTek | Serial reset *(in development)* |
| Samsung | Fastboot reboot |
| Google / Pixel | Fastboot reboot |
| Huawei | ADB reboot |
| Xiaomi | Fastboot / EDL reboot |
| Motorola | Fastboot reboot |
| HTC | Fastboot reboot |
| Sony | Fastboot reboot |
| OnePlus | Fastboot reboot |
| Realme | Fastboot reboot |
| Oppo | Fastboot reboot |
| Vivo | Fastboot reboot |
| Asus | Fastboot reboot |
| Lenovo | Fastboot reboot |
| Gionee / Foxconn | ADB reboot |

> ADB and Fastboot reboots are fully active. EDL & MediaTek serial reset are on the roadmap — they currently fall back to a generic ADB → Fastboot reset.

## ✅ Requirements

- **Python 3.8+** (available in `PATH`)
- **USB data cable** (not charge-only)
- **A working USB port** on your laptop
- **Administrator / root access** (required for driver installation)

## 🚀 Installation

```bash
# Windows
setup.bat

# Linux / macOS
chmod +x setup.sh && ./setup.sh
```

The setup script will:

1. Check your Python version.
2. Install all dependencies from `requirements.txt`.
3. Download ADB & Fastboot tools if they're not already bundled.

## 🎮 Usage

| Platform | Command |
|---|---|
| Windows | `main.bat` or `python main.py` *(run as Administrator)* |
| Linux / macOS | `./main.sh` or `sudo python3 main.py` |

Once running, the tool:

1. Prints colorized logs to the terminal.
2. Verifies admin/root privileges.
3. Installs required drivers automatically.
4. Enters polling mode — shows `[WAITING]` until a supported phone is plugged in.
5. Sends the trigger the moment a device appears, then prints `[SUCCESS]` + details.
6. The phone restarts within seconds.

## 📋 Log levels

| Level | Meaning |
|---|---|
| `[INFO]` | Normal step in progress |
| `[SUCCESS]` | Action completed |
| `[WARNING]` | Needs attention, but not fatal |
| `[ERROR]` | Something failed — tool auto-tries another path |

## 🛠️ Troubleshooting

**Phone not detected at all**
- Make sure you're using a data cable, not a charge-only one.
- Try another USB port (prefer USB 2.0 if USB 3.0 is unreliable).
- Confirm the phone actually reacts when plugged in (vibration / screen glow).

**Driver install fails on Windows**
- Run the tool as **Administrator** (right-click → *Run as administrator*).
- Temporarily disable driver signature enforcement:
  `Settings → Update & Security → Recovery → Restart now → Troubleshoot → Advanced options → Startup Settings → Restart → Disable driver signature enforcement`

**Phone still dead after trigger**
- Leave it connected for 10–15 minutes — the battery may be completely empty. The tool keeps polling and retries every ~30s automatically.

## 📁 Project structure

```
USB_Recovery_Trigger/
├── main.py                  # Entry point
├── main.bat / main.sh       # Launchers (Windows / Unix)
├── setup.bat / setup.sh     # One-shot installers
├── config/
│   └── vendor_map.json      # VID/PID → chipset database
├── drivers/
│   ├── adb/                 # Bundled ADB & Fastboot
│   ├── mtk/                 # MediaTek USB driver
│   ├── qualcomm/            # Qualcomm QDLoader driver
│   └── winusb/              # WinUSB backend
├── scripts/
│   ├── core/                # scanner, trigger, installer
│   ├── platforms/           # per-OS installer logic
│   └── utils/               # logger, downloader, backend setup
└── requirements.txt
```

## ⚠️ Disclaimer

This tool is designed for **emergency situations** — reviving a device that won't power on. Use it at your own risk. The authors are not responsible for data loss, bricked devices, or damage caused by misuse. Always have a backup of your data, and make sure you're authorized to operate on the device.

## 📄 License

A license file is not included yet. If you plan to use or redistribute this project, consider adding a license before publishing.

---

<p align="center">
  Built with 💙 · PRs welcome · Issues welcome
</p>
