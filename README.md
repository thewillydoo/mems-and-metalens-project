# MEMS Metalens AR Project - Integration Guide

## Overview
Complete Bluetooth-controlled MEMS metalens system for AR applications using:
- **PC GUI**: Python (Tkinter + pyserial)
- **Bluetooth**: RN4678 SPP module
- **MCU**: STM32G474
- **Hardware**: MEMS mirror + LED driver

---

## 📁 Project Files

### STM32 Firmware (C/HAL)
- `main.c` - Main application entry point, peripheral initialization
- `bt_uart.c` / `bt_uart.h` - Bluetooth command parser (SET/START/STOP)
- `hardware_control.c` / `hardware_control.h` - MEMS & LED control abstraction

### PC Software (Python)
- `mems_metalens_gui.py` - Tkinter GUI with real-time control

---

## 🔌 Hardware Connections

### RN4678 ↔ STM32G474
```
RN4678 TX    → STM32 USART2_RX (PA3 typical)
RN4678 RX    → STM32 USART2_TX (PA2 typical)
RN4678 GND   → STM32 GND
RN4678 VCC   → 3.3V (regulated)
```

**Optional pins:**
- `RN4678_RESET` → GPIO output (reset module from firmware)
- `RN4678_CONN` → GPIO input (connection status)

### MEMS Mirror Control
Configure in `hardware_control.c`:
```c
// Option 1: PWM-based DAC (TIM1 CH1/CH2)
// X-axis: TIM1_CH1 → external DAC or filter
// Y-axis: TIM1_CH2 → external DAC or filter

// Option 2: Internal DAC (DAC1 CH1/CH2)
// X-axis: DAC1_OUT1 (PA4)
// Y-axis: DAC1_OUT2 (PA5)
```

### LED Driver
```c
// Option 1: PWM brightness control
// LED PWM: TIM3_CH1 → LED driver enable

// Option 2: Simple GPIO
// LED_EN: GPIO output (high-side switch)
```

---

## 🛠️ STM32 Setup (CubeMX)

### 1. Clock Configuration
- System Clock: 170 MHz (maximum for STM32G474)
- APB1/APB2: Configure based on peripheral needs

### 2. USART2 (Bluetooth)
- **Mode**: Asynchronous
- **Baud Rate**: 115200
- **Word Length**: 8 bits
- **Stop Bits**: 1
- **Parity**: None
- **Enable Global Interrupt**: Yes

### 3. Timers (example for PWM DAC)
#### TIM1 - MEMS Control
- **Prescaler**: 169 (1 MHz timer clock @ 170 MHz)
- **Counter Period**: 4095 (12-bit resolution)
- **CH1**: PWM Generation (X-axis)
- **CH2**: PWM Generation (Y-axis)

#### TIM2 - Scan Update Timer
- **Prescaler**: 16999 (10 kHz @ 170 MHz)
- **Counter Period**: 9 (1 kHz update rate)
- **Enable Global Interrupt**: Yes

#### TIM3 - LED PWM
- **Prescaler**: 169
- **Counter Period**: 255 (8-bit brightness)
- **CH1**: PWM Generation

### 4. DAC (if using internal DAC)
- **DAC1 Channel 1**: Enabled (PA4)
- **DAC1 Channel 2**: Enabled (PA5)
- **Trigger**: Software trigger

### 5. GPIO
- Configure LED, optional status pins

---

## 📡 RN4678 Configuration

### Initial Setup (via UART adapter or PC)
Connect RN4678 to PC via USB-UART adapter before integrating with STM32.

1. **Enter Command Mode**
   ```
   $$$ (wait for response)
   ```

2. **Configure Device**
   ```
   SN,METALENS_AR          # Set device name
   SS,C0                   # Enable SPP (Serial Port Profile)
   ST,0                    # Disable configuration timer
   SU,115200               # Set baud rate to 115200
   R,1                     # Reboot to apply settings
   ```

3. **Pair with PC**
   - Windows: Settings → Bluetooth → Add Device
   - Look for "METALENS_AR"
   - Default PIN: `1234` (or check RN4678 datasheet)

4. **Find COM Port**
   - Windows Device Manager → Ports (COM & LPT)
   - Note the "Standard Serial over Bluetooth link (COMx)" port

---

## 💻 Python GUI Setup

### Requirements
```bash
pip install pyserial tkinter
```
(Note: `tkinter` is usually included with Python on Windows/macOS)

### Running the GUI
```bash
python mems_metalens_gui.py
```

### GUI Usage
1. **Connect**
   - Select COM port from dropdown (should show "METALENS_AR" or RN4678)
   - Click "Connect"
   - Status indicator turns green

2. **Control MEMS**
   - Adjust X/Y Amplitude sliders (0-255)
   - Adjust LED Brightness (0-255)
   - Select Pattern: RASTER / STATIC_POINT / LISSAJOUS
   - Click "Apply Settings" to send to STM32

3. **Scanning**
   - Click "Start Scan" to begin pattern
   - Click "Stop Scan" to halt

4. **Monitor**
   - Log window shows all commands sent (>) and responses (<)
   - OK:SET / OK:START / OK:STOP confirm successful execution

---

## 🔧 Firmware Customization

### To Add Your Hardware Pins

Edit `hardware_control.c`:

```c
// 1. Uncomment external handles at top:
extern TIM_HandleTypeDef htim1;  // Your MEMS timer
extern TIM_HandleTypeDef htim3;  // Your LED PWM timer

// 2. Fill in MEMS_SetXAmplitude():
void MEMS_SetXAmplitude(uint8_t x) {
    uint32_t duty = (x * htim1.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, duty);
}

// 3. Fill in MEMS_SetYAmplitude():
void MEMS_SetYAmplitude(uint8_t y) {
    uint32_t duty = (y * htim1.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, duty);
}

// 4. Fill in LED_SetBrightness():
void LED_SetBrightness(uint8_t b) {
    uint32_t duty = (b * htim3.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, duty);
}

// 5. Enable PWM in Hardware_Init():
void Hardware_Init(void) {
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1);
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_2);
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
    
    MEMS_SetXAmplitude(128);
    MEMS_SetYAmplitude(128);
    LED_SetBrightness(200);
}

// 6. Start scan timer in Scan_Start():
void Scan_Start(void) {
    scan_running = 1;
    scan_step = 0;
    HAL_TIM_Base_Start_IT(&htim2);  // Your scan update timer
}
```

### To Add Timer Interrupt

In `main.c` or `stm32g4xx_it.c`:
```c
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM2)  // Scan update timer
    {
        Scan_UpdateStep();
    }
}
```

---

## 📋 Command Protocol

All commands are ASCII text, newline-terminated.

### GUI → STM32

| Command | Format | Example | Description |
|---------|--------|---------|-------------|
| SET | `SET X=<0-255>;Y=<0-255>;B=<0-255>;PATTERN=<name>` | `SET X=120;Y=80;B=200;PATTERN=RASTER` | Set all parameters |
| START | `START` | `START` | Begin scanning with current pattern |
| STOP | `STOP` | `STOP` | Stop scanning |

### STM32 → GUI

| Response | Meaning |
|----------|---------|
| `OK:SET` | Settings applied successfully |
| `OK:START` | Scan started |
| `OK:STOP` | Scan stopped |
| `ERR:UNKNOWN_CMD` | Invalid command received |

---

## 🧪 Testing & Verification

### 1. UART Loopback Test
Before connecting RN4678:
- Short TX to RX on STM32
- Use a serial terminal (PuTTY, Tera Term)
- Type commands, should echo back

### 2. Bluetooth Connection Test
- Pair RN4678 with PC
- Open serial terminal on Bluetooth COM port
- Type `SET X=255;Y=0;B=100;PATTERN=STATIC_POINT`
- Should receive `OK:SET` response

### 3. MEMS Control Verification
- Apply different X/Y values via GUI
- Use oscilloscope to verify:
  - PWM duty cycle changes on TIM1_CH1/CH2
  - Or DAC output voltage changes

### 4. Scanning Pattern Test
```python
# In GUI:
1. Set Pattern = RASTER
2. X Amplitude = 200, Y Amplitude = 200
3. Click "Apply Settings"
4. Click "Start Scan"
5. Observe MEMS mirror sweeping in raster pattern
```

---

## 🐛 Troubleshooting

### GUI can't find COM port
- Ensure RN4678 is paired in Windows Bluetooth settings
- Check Device Manager for "Standard Serial over Bluetooth link"
- Try unpair and re-pair

### No response from STM32
- Verify USART2 TX/RX pins are correct
- Check baud rate matches (115200)
- Confirm BT_Init() and HAL_UART_Receive_IT() called
- Add BT_SendString("READY\r\n") after BT_Init() to test

### MEMS not moving
- Verify PWM/DAC output with oscilloscope
- Check that Hardware_Init() starts PWM channels
- Ensure external MEMS driver is powered
- Test with static values first (STATIC_POINT pattern)

### LED not changing brightness
- Verify LED driver enable pin connection
- Check PWM output with scope
- Test with GPIO (full on/off) first

### Scan pattern glitchy
- Reduce TIM2 update rate (lower frequency)
- Check that Scan_UpdateStep() is called from interrupt
- Verify no blocking code in interrupt handlers

---

## 📊 Performance Notes

- **Command latency**: ~10-50 ms (Bluetooth + processing)
- **Scan update rate**: 1 kHz typical (adjustable via TIM2)
- **MEMS bandwidth**: Limited by mirror resonance (~1-10 kHz)
- **Bluetooth throughput**: ~1 Mbps SPP (sufficient for control commands)

---

## 🎓 CDR Presentation Tips

1. **Demo Live Control**: Show GUI → Bluetooth → STM32 → MEMS in real-time
2. **Explain Protocol**: Walk through SET command parsing
3. **Show Waveforms**: Oscilloscope capture of MEMS drive signals
4. **Pattern Comparison**: Demonstrate RASTER vs LISSAJOUS scanning
5. **Latency Measurement**: Plot command response time

---

## 📦 Next Steps

- [ ] Configure CubeMX project with your specific pins
- [ ] Flash firmware to STM32G474
- [ ] Configure RN4678 Bluetooth module
- [ ] Pair with PC and note COM port
- [ ] Run Python GUI and connect
- [ ] Test with STATIC_POINT first
- [ ] Calibrate MEMS amplitude scaling
- [ ] Test scanning patterns
- [ ] Integrate with metalens optics

---

## 📞 Support

For questions about specific peripherals or pins, please provide:
- CubeMX `.ioc` file or pin configuration
- Schematic of MEMS driver circuit
- LED driver part number
- Oscilloscope captures if available

Good luck with your CDR! 🚀
