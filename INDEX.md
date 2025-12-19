# MEMS Metalens Project - Documentation Index

## 📚 Quick Navigation

### 🚀 Start Here
1. **[SUMMARY.md](SUMMARY.md)** - Project overview and quick start (5 minutes)
2. **[README.md](README.md)** - Comprehensive setup guide with all details

### 📖 Setup & Configuration
- **[BUILD.md](BUILD.md)** - Step-by-step build instructions for STM32 + Python
- **[RN4678_SETUP.md](RN4678_SETUP.md)** - Bluetooth module configuration guide

### 🔧 Technical Reference
- **[PROTOCOL.md](PROTOCOL.md)** - Command protocol specification (SET/START/STOP)
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture diagrams and data flow

---

## 📁 File Structure

```
mems/
│
├─── 📘 Documentation (Start here!)
│    ├── SUMMARY.md           ← Overview & quick start
│    ├── README.md            ← Main guide (comprehensive)
│    ├── BUILD.md             ← Build & flash instructions
│    ├── RN4678_SETUP.md      ← Bluetooth configuration
│    ├── PROTOCOL.md          ← Command protocol reference
│    ├── ARCHITECTURE.md      ← System diagrams
│    └── INDEX.md             ← This file
│
├─── 💻 STM32 Firmware (C/HAL)
│    ├── main.c               ← Application entry point
│    ├── bt_uart.c            ← Bluetooth command parser
│    ├── bt_uart.h            ← BT module interface
│    ├── hardware_control.c   ← MEMS/LED drivers + patterns
│    └── hardware_control.h   ← Hardware abstraction layer
│
└─── 🐍 Python Software
     ├── mems_metalens_gui.py ← Full Tkinter GUI
     └── test_bluetooth.py    ← Command-line test tool
```

---

## 📖 Documentation Guide by Task

### "I want to get started quickly"
→ Read **SUMMARY.md** (5 min overview + checklist)

### "I need to build and flash the firmware"
→ Follow **BUILD.md** (detailed STM32CubeIDE instructions)

### "I need to configure the Bluetooth module"
→ Follow **RN4678_SETUP.md** (AT commands + pairing)

### "I want to understand the system architecture"
→ Read **ARCHITECTURE.md** (block diagrams + data flow)

### "I need to customize the hardware pins"
→ Read **README.md** → "Firmware Customization" section

### "I want to add new commands or patterns"
→ Read **PROTOCOL.md** → "Extension Ideas"  
→ Edit `bt_uart.c` and `hardware_control.c`

### "I'm getting errors or nothing works"
→ Check **BUILD.md** → "Troubleshooting" section  
→ Check **README.md** → "Troubleshooting" section

### "I need to prepare for my CDR presentation"
→ Read **SUMMARY.md** → "For Your CDR Presentation"  
→ Read **ARCHITECTURE.md** for presentation diagrams

---

## 🎯 Common Workflows

### First-Time Setup (Fresh Project)

```
1. Read SUMMARY.md (understand what you're building)
2. Follow BUILD.md steps 1-4 (CubeMX + code integration)
3. Follow RN4678_SETUP.md (configure Bluetooth)
4. Flash firmware & test with test_bluetooth.py
5. Run GUI and verify control
```

### Customizing for Your Hardware

```
1. Generate CubeMX project with your peripherals
2. Note which TIM/DAC pins you're using
3. Edit hardware_control.c:
   - Uncomment timer handles
   - Fill in MEMS_SetXAmplitude() with your PWM/DAC code
   - Fill in MEMS_SetYAmplitude()
   - Fill in LED_SetBrightness()
   - Enable PWM in Hardware_Init()
4. Rebuild & reflash
5. Test with oscilloscope
```

### Adding New Features

```
To add a new scan pattern:
1. Edit hardware_control.c → Scan_UpdateStep()
2. Add new pattern case (e.g., "SPIRAL")
3. Edit mems_metalens_gui.py → pattern dropdown values
4. Rebuild firmware & test

To add a new command:
1. Edit bt_uart.c → BT_ProcessLine()
2. Add new command parser (e.g., "CALIBRATE")
3. Implement handler function
4. Test with test_bluetooth.py
```

### Troubleshooting Issues

```
Problem: No COM port found
→ RN4678_SETUP.md → "Troubleshooting" section

Problem: Firmware won't build
→ BUILD.md → "Common Build Errors"

Problem: No UART response
→ README.md → "Troubleshooting" → "No response from STM32"

Problem: MEMS not moving
→ README.md → "Troubleshooting" → "MEMS not moving"
```

---

## 📊 Code Reference by Function

### Want to understand how commands are parsed?
→ `bt_uart.c` → `BT_ProcessLine()` (line ~65)

### Want to see scan pattern math?
→ `hardware_control.c` → `Scan_UpdateStep()` (line ~120)

### Want to customize MEMS control?
→ `hardware_control.c` → `MEMS_SetXAmplitude()` (line ~35)

### Want to modify GUI layout?
→ `mems_metalens_gui.py` → `_build_ui()` (line ~20)

### Want to change protocol format?
→ `bt_uart.c` → `BT_HandleSet()` (line ~90)  
→ `PROTOCOL.md` for format specification

---

## 🎓 Learning Path

### Beginner (Just getting started)
1. SUMMARY.md - Understand the system
2. BUILD.md - Follow step-by-step
3. Test with GUI - Verify it works

### Intermediate (Customizing hardware)
1. README.md - "Firmware Customization" section
2. hardware_control.c - Modify for your pins
3. ARCHITECTURE.md - Understand data flow

### Advanced (Adding features)
1. PROTOCOL.md - Understand command format
2. bt_uart.c - Add new commands
3. hardware_control.c - Add new patterns
4. mems_metalens_gui.py - Extend GUI

---

## 📄 File Descriptions

### Documentation Files

| File | Purpose | When to Read |
|------|---------|--------------|
| **SUMMARY.md** | Project overview & quick start | First time, before CDR |
| **README.md** | Comprehensive guide | Reference during setup |
| **BUILD.md** | Build & flash instructions | When compiling firmware |
| **RN4678_SETUP.md** | Bluetooth configuration | When pairing device |
| **PROTOCOL.md** | Command specification | When adding features |
| **ARCHITECTURE.md** | System diagrams | For presentations, debugging |
| **INDEX.md** | This navigation guide | When you're lost! |

### Source Code Files

| File | Language | Purpose | Lines |
|------|----------|---------|-------|
| **main.c** | C | MCU initialization & main loop | ~100 |
| **bt_uart.c** | C | Command parser (SET/START/STOP) | ~135 |
| **bt_uart.h** | C | BT interface declarations | ~10 |
| **hardware_control.c** | C | MEMS/LED drivers + scan patterns | ~230 |
| **hardware_control.h** | C | Hardware API declarations | ~30 |
| **mems_metalens_gui.py** | Python | Full GUI with sliders & logging | ~220 |
| **test_bluetooth.py** | Python | Command-line testing tool | ~110 |

---

## 🔍 Search Guide

### "How do I...?"

| Question | Answer Location |
|----------|-----------------|
| ...configure USART2? | BUILD.md → "STM32 Setup" → "USART2" |
| ...pair the Bluetooth module? | RN4678_SETUP.md → "PC Pairing" |
| ...send a command from Python? | PROTOCOL.md → "Python Example" |
| ...add a new scan pattern? | README.md → "Customization Guide" |
| ...change scan speed? | README.md → "Change Scan Speed" |
| ...understand the protocol? | PROTOCOL.md → entire file |
| ...prepare for CDR? | SUMMARY.md → "For Your CDR Presentation" |
| ...troubleshoot Bluetooth? | RN4678_SETUP.md → "Troubleshooting" |
| ...understand timing? | ARCHITECTURE.md → "Timing Diagram" |
| ...find example commands? | PROTOCOL.md → "Typical Usage Sequences" |

---

## 🎯 Quick Command Reference

```bash
# Build firmware (STM32CubeIDE)
Project → Build All (Ctrl+B)

# Flash firmware
Run → Debug As → STM32 C/C++ Application

# Install Python dependencies
pip install pyserial

# Run GUI
python mems_metalens_gui.py

# Run test tool
python test_bluetooth.py

# Configure RN4678 (via terminal)
$$$ (enter command mode)
SN,METALENS_AR
SS,C0
SU,115200
R,1
```

---

## 📞 Getting Help

**Before asking for help:**
1. ✓ Check relevant documentation file (use table above)
2. ✓ Try troubleshooting section in BUILD.md or README.md
3. ✓ Verify basic connections (power, UART, Bluetooth pairing)
4. ✓ Test with oscilloscope if available

**When asking for help, provide:**
- Which documentation file you followed
- What step you're stuck on
- Error messages (build or runtime)
- Oscilloscope captures (if hardware issue)
- Your pin configuration (from CubeMX .ioc file)

---

## 📐 Project Statistics

- **Total Documentation**: 7 files, ~3000 lines
- **Total Code**: 7 files, ~950 lines
- **Supported Platforms**: Windows, macOS, Linux (Python), STM32G474 (firmware)
- **Programming Languages**: C (firmware), Python (GUI)
- **External Dependencies**: STM32 HAL, pyserial, tkinter
- **Estimated Setup Time**: 2-4 hours (with docs)
- **Estimated Customization Time**: 1-2 hours (for your pins)

---

## 🚀 Next Steps

**If you're just starting:**
→ Open **SUMMARY.md** and read for 5 minutes

**If you're ready to build:**
→ Open **BUILD.md** and follow step-by-step

**If you're stuck:**
→ Check the "Search Guide" table above

**If you're preparing for CDR:**
→ Review **SUMMARY.md** → "For Your CDR Presentation"  
→ Study **ARCHITECTURE.md** for presentation slides

---

## ✅ Completion Checklist

Use this to track your progress:

### Setup
- [ ] Read SUMMARY.md
- [ ] Created STM32CubeMX project
- [ ] Copied source files to project
- [ ] Configured RN4678 Bluetooth module
- [ ] Paired with PC and noted COM port

### Build
- [ ] Firmware compiles without errors
- [ ] Flashed to STM32G474
- [ ] Python dependencies installed
- [ ] GUI runs without errors

### Testing
- [ ] UART loopback test passed
- [ ] Bluetooth commands work
- [ ] PWM outputs verified
- [ ] All scan patterns tested
- [ ] LED brightness control confirmed

### Customization
- [ ] Updated hardware_control.c with your pins
- [ ] MEMS control verified on scope
- [ ] Scan patterns working with your hardware
- [ ] GUI connects and controls successfully

### CDR Prep
- [ ] Reviewed presentation tips in SUMMARY.md
- [ ] Prepared live demo script
- [ ] Captured oscilloscope traces
- [ ] Tested all features
- [ ] Backup plan ready (video if live demo fails)

---

**Happy building! 🎉**

*For any section marked "→ See [FILE]", open that file for detailed information.*
