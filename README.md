# 🐧 Linux Automation Config

> An interactive TUI-based configuration tool for Debian-based Linux distributions.  
> Simplifies network setup, firewall management, OVS configuration, and system monitoring — all from a single terminal interface.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Modules](#modules)
- [Logging](#logging)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

**Linux Automation Config** is a Python-based terminal UI tool designed to make Linux system administration easier and faster. Instead of memorizing complex commands, you interact with a clean menu-driven interface powered by `prompt_toolkit`.

The project is structured in phases, each covering a different area of system administration:

| Phase | Module | Description |
|-------|--------|-------------|
| Phase 1 | Network Configuration | Interface setup, IP assignment, routing |
| Phase 2 | nftables | Firewall rule management |
| Phase 3 | Open vSwitch (OVS) | Virtual switch management |
| Phase 4 | Monitoring | System and network monitoring |

---

## ✨ Features

- 🖥️ **Interactive TUI** — clean radio-list menus, no GUI needed
- 🌐 **Network Configuration** — manage interfaces and IP settings
- 🔥 **nftables Firewall** — add, list, and delete firewall rules
- 🔀 **OVS Management** — manage Open vSwitch bridges and ports
- 📊 **System Monitoring** — real-time system stats
- 📝 **Structured Logging** — per-phase log files with optional file output
- 🔒 **Root Privilege Check** — safe guard for sensitive operations
- 💾 **Persistent nftables Rules** — auto-save to `/etc/nftables.conf`

---

## 📁 Project Structure

```
linux-automation-config/
├── tui.py               # Main entry point — application menu
├── tui_widgets.py       # Reusable TUI widget components
├── utils.py             # Shared utilities (root check, rule saving)
├── validation.py        # Input validation helpers
├── log.py               # Logging setup per phase
├── nft_delete.py        # nftables rule deletion logic
│
├── phase_1/             # Network configuration module
├── phase_2/             # nftables firewall module
├── phase_3/             # Open vSwitch (OVS) module
├── phase_4/             # Monitoring module
│
├── logs/                # Log files directory
└── Doc/                 # Documentation files
```

---

## ⚙️ Requirements

- **OS:** Debian-based Linux (Ubuntu, Debian, Kali, etc.)
- **Python:** 3.8+
- **Root access:** Required for most operations

### Python Dependencies

```bash
pip install prompt_toolkit
```

### System Tools (must be installed)

```bash
sudo apt install nftables openvswitch-switch
```

---

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/abolfazldev2/linux-automation-config.git
cd linux-automation-config

# Install Python dependencies
pip install prompt_toolkit

# Make the main script executable
chmod +x tui.py
```

---

## 🎮 Usage

### Run the application

```bash
sudo python3 tui.py
```

### Enable file logging

```bash
sudo python3 tui.py --log
```

When launched, you will see the main menu:

```
╔══════════════════════════════╗
║      Linux Automation        ║
║   Select an option:          ║
║                              ║
║  ● Network Configuration     ║
║  ○ nftables                  ║
║  ○ Manage OVS                ║
║  ○ Monitoring                ║
║  ○ Exit                      ║
╚══════════════════════════════╝
```

Navigate with arrow keys and press **Enter** to select.

---

## 🔧 Modules

### Phase 1 — Network Configuration
Manage network interfaces on your Debian-based system:
- View active interfaces
- Configure static IP addresses
- Manage default routes

### Phase 2 — nftables
Interactive firewall management using nftables:
- List current rules
- Add new input/output rules
- Delete specific rules
- Persist rules to `/etc/nftables.conf`

### Phase 3 — Open vSwitch (OVS)
Manage virtual network switches:
- Create and delete OVS bridges
- Add/remove ports
- View switch status

### Phase 4 — Monitoring
Real-time system monitoring:
- CPU and memory usage
- Network interface stats
- Active connections

---

## 📝 Logging

Logs are organized per phase and stored in the `logs/` directory.

| Flag | Behavior |
|------|----------|
| *(default)* | Logs to console only |
| `--log` | Logs to both console and file |

Log files are named by phase (e.g., `logs/phase1.log`, `logs/phase2.log`).

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'Add some feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

Please make sure your code follows the existing structure and includes appropriate logging.

---

## ⚠️ Disclaimer

This tool executes system-level commands and requires **root privileges**. Use with care in production environments. Always test in a safe/staging environment first.

---

## 📄 License

This project is open-source. Feel free to use, modify, and distribute.

---

<p align="center">Made with ❤️ for Linux administrators</p>
