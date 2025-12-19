# Build & Flash Instructions

## Prerequisites

### For STM32 Development
- [ ] STM32CubeIDE installed (or Keil/IAR)
- [ ] ST-Link drivers installed
- [ ] ST-Link/V2 programmer connected to STM32G474

### For Python GUI
- [ ] Python 3.8+ installed
- [ ] pyserial library: `pip install pyserial`
- [ ] tkinter (included with Python on Windows/macOS)

### For Bluetooth
- [ ] RN4678 module configured (see RN4678_SETUP.md)
- [ ] PC Bluetooth enabled and paired with RN4678
- [ ] COM port noted from Device Manager

---

## Step-by-Step Build Process

### 1. Create STM32 Project (CubeMX)

#### A. New Project
1. Open STM32CubeMX
2. File → New Project
3. Select your MCU: **STM32G474RETx** (or your specific variant)
4. Start Project

#### B. Configure Peripherals

**USART2 (Bluetooth)**
- Mode: Asynchronous
- Baud: 115200
- Word Length: 8 Bits
- Stop Bits: 1
- Parity: None
- NVIC Settings: ✓ USART2 global interrupt

**TIM1 (MEMS PWM/DAC - example)**
- Clock Source: Internal Clock
- Channel 1: PWM Generation CH1
- Channel 2: PWM Generation CH2
- Prescaler: 169 (for 1 MHz @ 170 MHz clock)
- Counter Period: 4095 (12-bit resolution)

**TIM2 (Scan Timing)**
- Clock Source: Internal Clock
- Prescaler: 16999 (10 kHz)
- Counter Period: 9 (1 kHz interrupt rate)
- NVIC Settings: ✓ TIM2 global interrupt

**TIM3 (LED PWM)**
- Clock Source: Internal Clock
- Channel 1: PWM Generation CH1
- Prescaler: 169
- Counter Period: 255 (8-bit brightness)

**GPIO (optional)**
- Configure pins for:
  - BT_RESET (output)
  - BT_CONN (input)
  - LED_EN (output)

#### C. Generate Code
1. Project Manager tab:
   - Project Name: `mems_metalens`
   - Toolchain: STM32CubeIDE
   - Location: Choose directory
2. Click **GENERATE CODE**
3. Open in IDE

### 2. Add Project Files

Copy these files to your project:

```
STM32_Project/
├── Core/
│   ├── Inc/
│   │   ├── bt_uart.h              ← Copy here
│   │   ├── hardware_control.h     ← Copy here
│   │   └── main.h
│   └── Src/
│       ├── bt_uart.c              ← Copy here
│       ├── hardware_control.c     ← Copy here
│       ├── main.c                 ← Replace with provided version
│       └── stm32g4xx_it.c
```

### 3. Modify Generated Code

#### In `main.c`:
Already done if you copied the provided `main.c`. If not:

```c
/* USER CODE BEGIN Includes */
#include "bt_uart.h"
#include "hardware_control.h"
/* USER CODE END Includes */

/* USER CODE BEGIN 2 */
Hardware_Init();
BT_Init();
/* USER CODE END 2 */
```

#### In `stm32g4xx_it.c`:
Add at bottom (or in USER CODE sections):

```c
/* USER CODE BEGIN 1 */
#include "bt_uart.h"
#include "hardware_control.h"
/* USER CODE END 1 */

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART2)
    {
        BT_UART_RxCallback();
    }
}

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM2)
    {
        Scan_UpdateStep();
    }
}
```

### 4. Configure Hardware Control

Edit `hardware_control.c`:

1. **Uncomment timer handles:**
```c
extern TIM_HandleTypeDef htim1;
extern TIM_HandleTypeDef htim2;
extern TIM_HandleTypeDef htim3;
```

2. **Fill in MEMS control functions** (see comments in file)

3. **Enable PWM in Hardware_Init():**
```c
HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1);
HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_2);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
```

### 5. Build Firmware

#### STM32CubeIDE:
1. Project → Build All (Ctrl+B)
2. Check console for errors
3. Should produce `.elf` and `.bin` files in `Debug/` folder

#### Common Build Errors:
- **Undefined reference to HAL functions**: Check CubeMX generated correct peripheral code
- **Multiple definition of main**: Ensure only one `main.c` in build
- **Missing includes**: Add `-I../Core/Inc` to include paths

### 6. Flash Firmware

#### Using ST-Link:
1. Connect ST-Link to STM32G474:
   - SWDIO → SWDIO
   - SWCLK → SWCLK
   - GND → GND
   - 3.3V → VDD (optional, for power)

2. In STM32CubeIDE:
   - Run → Debug As → STM32 C/C++ Application
   - Or: Run → Run As → STM32 C/C++ Application

3. Firmware flashes and runs automatically

#### Using ST-Link Utility (standalone):
1. Open STM32 ST-Link Utility
2. Target → Connect
3. File → Open file → select `.bin` or `.hex`
4. Target → Program & Verify
5. Address: `0x08000000` (Flash start)

### 7. Verify Firmware

**Power on LED test:**
After flashing, LED should light up (if Hardware_Init() sets brightness to 200).

**UART test:**
- Connect USB-UART adapter to USART2 TX/RX
- Open serial terminal (115200 8N1)
- Send: `SET X=128;Y=128;B=255;PATTERN=STATIC_POINT`
- Expect: `OK:SET`

---

## Python GUI Setup

### 1. Install Dependencies
```bash
pip install pyserial
```

### 2. Configure RN4678
See `RN4678_SETUP.md` for detailed instructions.

Quick version:
1. Connect RN4678 to PC via USB-UART adapter
2. Send `$$$` to enter command mode
3. Send:
   ```
   SN,METALENS_AR
   SS,C0
   SU,115200
   R,1
   ```

### 3. Pair Bluetooth
1. Windows: Settings → Bluetooth → Add device
2. Select "METALENS_AR"
3. PIN: 1234 (default)
4. Note COM port from Device Manager

### 4. Run GUI
```bash
cd path\to\mems
python mems_metalens_gui.py
```

### 5. Test Connection
1. Select COM port
2. Click "Connect"
3. Status indicator → green
4. Apply settings and test

---

## Quick Test (without GUI)

Use the command-line test tool:

```bash
python test_bluetooth.py
```

This will:
- List available COM ports
- Send test commands
- Display responses

---

## Troubleshooting

### Firmware won't flash
- Check ST-Link connections
- Try "Connect Under Reset" in STM32 ST-Link Utility
- Verify power supply is stable 3.3V

### No UART response
- Check TX/RX pins in CubeMX match hardware
- Verify baud rate is 115200
- Add debug LED toggle in BT_UART_RxCallback() to confirm interrupt

### Python can't find pyserial
```bash
pip install --upgrade pyserial
# or
python -m pip install pyserial
```

### COM port not found
- Check Device Manager → Ports
- Ensure RN4678 is paired
- Try unpairing and re-pairing

### Build errors with HAL
- Regenerate code in CubeMX
- Clean build: Project → Clean
- Check STM32CubeG4 firmware package is installed

---

## Optional: Debug Configuration

### Enable SWD Debug Prints
Add to `main.c`:

```c
#include <stdio.h>

int _write(int file, char *ptr, int len) {
    HAL_UART_Transmit(&huart2, (uint8_t*)ptr, len, HAL_MAX_DELAY);
    return len;
}

// Then use printf():
printf("Debug: X=%d, Y=%d\n", x, y);
```

### Live Expressions (STM32CubeIDE)
While debugging, monitor:
- `current_x_amplitude`
- `current_y_amplitude`
- `scan_running`
- `scan_step`

---

## Next Steps After Successful Build

- [ ] Calibrate MEMS amplitude scaling
- [ ] Tune scan patterns for your specific mirror
- [ ] Add error handling for lost Bluetooth connection
- [ ] Implement feedback from sensors (if available)
- [ ] Optimize PWM frequency for MEMS resonance
- [ ] Add pattern presets to GUI
- [ ] Log data for CDR analysis

---

## File Checklist

**STM32 Firmware:**
- [x] main.c
- [x] bt_uart.c / bt_uart.h
- [x] hardware_control.c / hardware_control.h
- [x] stm32g4xx_it.c (modified)

**Python:**
- [x] mems_metalens_gui.py
- [x] test_bluetooth.py

**Documentation:**
- [x] README.md
- [x] RN4678_SETUP.md
- [x] BUILD.md (this file)

**Hardware:**
- [ ] RN4678 connected to USART2
- [ ] MEMS driver connected to TIM1 CH1/CH2
- [ ] LED driver connected to TIM3 CH1
- [ ] Power supplies verified (3.3V for MCU, voltage for MEMS/LED)

Good luck! 🎯
