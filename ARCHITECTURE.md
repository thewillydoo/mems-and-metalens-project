                                        # System Architecture & Data Flow

## High-Level Block Diagram

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                         PC / LAPTOP                            ┃
┃  ┌──────────────────────────────────────────────────────────┐  ┃
┃  │  Python GUI (mems_metalens_gui.py)                       │  ┃
┃  │  ┌────────────┐  ┌────────────┐  ┌──────────┐           │  ┃
┃  │  │ X Slider   │  │ Y Slider   │  │ Pattern  │           │  ┃
┃  │  │  (0-255)   │  │  (0-255)   │  │ Selector │           │  ┃
┃  │  └────────────┘  └────────────┘  └──────────┘           │  ┃
┃  │  ┌────────────┐  ┌─────────┐  ┌─────────┐               │  ┃
┃  │  │ Brightness │  │  START  │  │  STOP   │               │  ┃
┃  │  │  (0-255)   │  │  Scan   │  │  Scan   │               │  ┃
┃  │  └────────────┘  └─────────┘  └─────────┘               │  ┃
┃  │                                                           │  ┃
┃  │  ┌────────────────────────────────────────────────────┐  │  ┃
┃  │  │ Log Window                                         │  │  ┃
┃  │  │ > SET X=200;Y=150;B=255;PATTERN=RASTER            │  │  ┃
┃  │  │ < OK:SET                                           │  │  ┃
┃  │  │ > START                                            │  │  ┃
┃  │  │ < OK:START                                         │  │  ┃
┃  │  └────────────────────────────────────────────────────┘  │  ┃
┃  │                                                           │  ┃
┃  │  pyserial library (COM port communication)               │  ┃
┃  └─────────────────────────┬─────────────────────────────────┘  ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                             │
                             │ Bluetooth SPP
                             │ Virtual COM Port
                             │ 115200 baud, 8N1
                             │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                         RN4678 MODULE                          ┃
┃                                                                 ┃
┃   ┌───────────────────────────────────────────────────────┐   ┃
┃   │  Bluetooth 4.2 Classic SPP                            │   ┃
┃   │  - Device Name: METALENS_AR                           │   ┃
┃   │  - PIN: 1234 (default)                                │   ┃
┃   │  - Transparent serial bridge                          │   ┃
┃   │  - No firmware changes needed                         │   ┃
┃   └───────────────────────────────────────────────────────┘   ┃
┃                                                                 ┃
┃   TX ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓                     ┃
┃   RX ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━┛
                                           │
                                           │ UART (crossover)
                                           │ 115200, 8N1
                                           │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━┓
┃                    STM32G474 MCU         │                    ┃
┃                                          ▼                    ┃
┃   ┌──────────────────────────────────────────────────────┐   ┃
┃   │  USART2 (PA2/PA3)                                    │   ┃
┃   │  - Interrupt-based RX                                │   ┃
┃   │  - Line-buffered (128 bytes)                         │   ┃
┃   │  - HAL_UART_Receive_IT()                             │   ┃
┃   └────────────────────────┬─────────────────────────────┘   ┃
┃                            │                                  ┃
┃   ┌────────────────────────▼─────────────────────────────┐   ┃
┃   │  bt_uart.c - Command Parser                          │   ┃
┃   │  ┌────────────────────────────────────────────────┐  │   ┃
┃   │  │ BT_ProcessLine()                               │  │   ┃
┃   │  │  ├── SET → BT_HandleSet()                      │  │   ┃
┃   │  │  ├── START → BT_HandleStart()                  │  │   ┃
┃   │  │  └── STOP → BT_HandleStop()                    │  │   ┃
┃   │  └────────────────────────────────────────────────┘  │   ┃
┃   └────────────────────────┬─────────────────────────────┘   ┃
┃                            │                                  ┃
┃   ┌────────────────────────▼─────────────────────────────┐   ┃
┃   │  hardware_control.c - Hardware Abstraction          │   ┃
┃   │  ┌────────────────────────────────────────────────┐ │   ┃
┃   │  │ MEMS_SetXAmplitude(x)                          │ │   ┃
┃   │  │ MEMS_SetYAmplitude(y)                          │ │   ┃
┃   │  │ LED_SetBrightness(b)                           │ │   ┃
┃   │  │ Scan_SetPattern(pattern)                       │ │   ┃
┃   │  │ Scan_Start() / Scan_Stop()                     │ │   ┃
┃   │  └────────────────────────────────────────────────┘ │   ┃
┃   │                                                      │   ┃
┃   │  ┌────────────────────────────────────────────────┐ │   ┃
┃   │  │ Scan_UpdateStep() - Called by TIM2 @ 1kHz     │ │   ┃
┃   │  │  ├── RASTER pattern (8×32 grid)               │ │   ┃
┃   │  │  ├── LISSAJOUS pattern (3:2 ratio)            │ │   ┃
┃   │  │  └── STATIC_POINT (hold X,Y)                  │ │   ┃
┃   │  └────────────────────────────────────────────────┘ │   ┃
┃   └────────────────────────┬─────────────────────────────┘   ┃
┃                            │                                  ┃
┃   ┌────────────────────────┴─────────────────────────────┐   ┃
┃   │  Timer/PWM Peripherals                               │   ┃
┃   │  ┌──────────┐  ┌──────────┐  ┌──────────┐           │   ┃
┃   │  │  TIM1    │  │  TIM2    │  │  TIM3    │           │   ┃
┃   │  │  CH1: X  │  │  Scan    │  │  CH1:LED │           │   ┃
┃   │  │  CH2: Y  │  │  Timer   │  │  PWM     │           │   ┃
┃   │  └────┬─────┘  └────┬─────┘  └────┬─────┘           │   ┃
┃   └───────┼─────────────┼─────────────┼──────────────────┘   ┃
┗━━━━━━━━━━┿━━━━━━━━━━━━━┿━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━┛
            │             │             │
            │ PWM out     │ 1kHz IRQ    │ PWM out
            │             │             │
  ┏━━━━━━━━━┿━━━━━┓       │      ┏━━━━━━┿━━━━━━━┓
  ┃  MEMS Driver  ┃       │      ┃  LED Driver  ┃
  ┃  ┌─────────┐  ┃       │      ┃  ┌────────┐  ┃
  ┃  │ X-axis  │◄─┼───────┘      ┃  │  LED   │◄─┼─────┐
  ┃  │ Actuator│  ┃              ┃  │  Array │  ┃     │
  ┃  └─────────┘  ┃              ┃  └────────┘  ┃     │
  ┃  ┌─────────┐  ┃              ┃              ┃     │
  ┃  │ Y-axis  │◄─┼──────────────┼──────────────┘     │
  ┃  │ Actuator│  ┃              ┃                     │
  ┃  └─────────┘  ┃              ┗━━━━━━━━━━━━━━━━━━━━┛
  ┗━━━━━━━┬━━━━━━━┛
          │
  ┏━━━━━━━┿━━━━━━━━━━━┓
  ┃   MEMS Mirror      ┃
  ┃   (2-axis tilt)    ┃
  ┃        │           ┃
  ┃        ▼           ┃
  ┃  ┌──────────────┐  ┃
  ┃  │  Metalens    │  ┃
  ┃  │  Array       │  ┃
  ┃  └──────────────┘  ┃
  ┃        │           ┃
  ┃        ▼           ┃
  ┃   AR Projection    ┃
  ┗━━━━━━━━━━━━━━━━━━━━┛
```

---

## Command Flow Example

### User adjusts slider and clicks "Apply Settings"

```
┌─────────────────────────────────────────────────────────────────┐
│ Step 1: User Interaction                                        │
├─────────────────────────────────────────────────────────────────┤
│ GUI: User moves X slider to 200                                 │
│ GUI: User moves Y slider to 150                                 │
│ GUI: User selects "RASTER" pattern                              │
│ GUI: User clicks "Apply Settings"                               │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 2: Command Generation (Python)                             │
├─────────────────────────────────────────────────────────────────┤
│ GUI: Format command string                                      │
│      cmd = "SET X=200;Y=150;B=255;PATTERN=RASTER\n"             │
│ GUI: Send via serial port                                       │
│      ser.write(cmd.encode('ascii'))                             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │ ~10-50ms (Bluetooth latency)
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 3: Bluetooth Transmission                                  │
├─────────────────────────────────────────────────────────────────┤
│ RN4678: Receive from PC over Bluetooth SPP                      │
│ RN4678: Forward bytes directly to UART TX pin                   │
│         (transparent bridge, no processing)                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │ UART @ 115200 baud (~0.7ms for command)
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 4: UART Reception (STM32)                                  │
├─────────────────────────────────────────────────────────────────┤
│ USART2: Receive byte via interrupt                              │
│ ISR: Store in rx_line_buf[]                                     │
│ ISR: On '\n', call BT_ProcessLine(rx_line_buf)                  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 5: Command Parsing (bt_uart.c)                             │
├─────────────────────────────────────────────────────────────────┤
│ BT_ProcessLine():                                               │
│   ├─ Detect "SET" command                                       │
│   └─ Call BT_HandleSet(params)                                  │
│                                                                  │
│ BT_HandleSet():                                                 │
│   ├─ Parse "X=200" → x = 200                                    │
│   ├─ Parse "Y=150" → y = 150                                    │
│   ├─ Parse "B=255" → b = 255                                    │
│   ├─ Parse "PATTERN=RASTER" → pattern = "RASTER"               │
│   ├─ Clamp values to 0-255                                      │
│   ├─ Call MEMS_SetXAmplitude(200)                              │
│   ├─ Call MEMS_SetYAmplitude(150)                              │
│   ├─ Call LED_SetBrightness(255)                               │
│   ├─ Call Scan_SetPattern("RASTER")                            │
│   └─ Send response: "OK:SET\r\n"                                │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 6: Hardware Control (hardware_control.c)                   │
├─────────────────────────────────────────────────────────────────┤
│ MEMS_SetXAmplitude(200):                                        │
│   ├─ Store in current_x_amplitude                               │
│   ├─ Calculate duty = (200 * TIM1.Period) / 255                │
│   └─ __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, duty)        │
│                                                                  │
│ MEMS_SetYAmplitude(150):                                        │
│   ├─ Store in current_y_amplitude                               │
│   ├─ Calculate duty = (150 * TIM1.Period) / 255                │
│   └─ __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, duty)        │
│                                                                  │
│ LED_SetBrightness(255):                                         │
│   ├─ Store in current_brightness                                │
│   ├─ Calculate duty = (255 * TIM3.Period) / 255                │
│   └─ __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, duty)        │
│                                                                  │
│ Scan_SetPattern("RASTER"):                                      │
│   └─ Store in current_pattern[]                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 7: PWM Output                                              │
├─────────────────────────────────────────────────────────────────┤
│ TIM1 CH1: PWM duty cycle changed → X-axis drive voltage updated │
│ TIM1 CH2: PWM duty cycle changed → Y-axis drive voltage updated │
│ TIM3 CH1: PWM duty cycle changed → LED brightness updated       │
│                                                                  │
│ MEMS mirror responds → beam deflection angle changes            │
│ LED responds → illumination brightness changes                  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Step 8: Response (STM32 → PC)                                   │
├─────────────────────────────────────────────────────────────────┤
│ STM32: BT_SendString("OK:SET\r\n")                              │
│ USART2: Transmit via HAL_UART_Transmit()                        │
│ RN4678: Forward to PC via Bluetooth                             │
│ GUI: Receive in background thread → display in log              │
│      "< OK:SET"                                                  │
└─────────────────────────────────────────────────────────────────┘

Total latency: ~15-100ms (GUI → visible hardware change)
```

---

## Scan Pattern Update Cycle

### After user clicks "Start Scan"

```
┌─────────────────────────────────────────────────────────────────┐
│ Initial State                                                   │
├─────────────────────────────────────────────────────────────────┤
│ GUI: User clicks "Start Scan"                                   │
│ Command: "START\n" sent to STM32                                │
│ STM32: Scan_Start() called                                      │
│   ├─ Set scan_running = 1                                       │
│   ├─ Reset scan_step = 0                                        │
│   └─ HAL_TIM_Base_Start_IT(&htim2)  // Start 1kHz timer        │
└─────────────────────────────────────────────────────────────────┘

         ▼ Every 1ms (TIM2 interrupt)

┌─────────────────────────────────────────────────────────────────┐
│ Interrupt: HAL_TIM_PeriodElapsedCallback()                      │
├─────────────────────────────────────────────────────────────────┤
│ TIM2 IRQ fires (1kHz rate)                                      │
│ Call: Scan_UpdateStep()                                         │
│                                                                  │
│ IF current_pattern == "RASTER":                                 │
│   ├─ Calculate row = scan_step / 32  (0-7)                      │
│   ├─ Calculate col = (scan_step % 32) * 8  (0-255)             │
│   ├─ x_pos = col                                                │
│   ├─ y_pos = row * 32                                           │
│   ├─ scan_step++  (0-255, then wrap)                            │
│   │                                                              │
│   ├─ Scale by amplitude:                                        │
│   │   x_scaled = (x_pos * current_x_amplitude) / 255            │
│   │   y_scaled = (y_pos * current_y_amplitude) / 255            │
│   │                                                              │
│   └─ Update hardware:                                           │
│       MEMS_SetXAmplitude(x_scaled)                              │
│       MEMS_SetYAmplitude(y_scaled)                              │
│       (PWM duty cycles updated)                                 │
└─────────────────────────────────────────────────────────────────┘

         ▼ MEMS responds (typically 100µs - 1ms)

┌─────────────────────────────────────────────────────────────────┐
│ Physical Response                                               │
├─────────────────────────────────────────────────────────────────┤
│ MEMS mirror tilts to new X,Y angle                              │
│ Laser/LED beam deflects to new position                         │
│ Metalens focuses at new point in scan pattern                   │
│                                                                  │
│ Net result: Raster scan at ~4 frames/second                     │
│   (256 steps ÷ 1000 steps/sec = 0.256s per frame)              │
└─────────────────────────────────────────────────────────────────┘

         ▼ Repeat until STOP command received

┌─────────────────────────────────────────────────────────────────┐
│ Stop State                                                      │
├─────────────────────────────────────────────────────────────────┤
│ GUI: User clicks "Stop Scan"                                    │
│ Command: "STOP\n" sent to STM32                                 │
│ STM32: Scan_Stop() called                                       │
│   ├─ Set scan_running = 0                                       │
│   └─ HAL_TIM_Base_Stop_IT(&htim2)  // Stop timer               │
│                                                                  │
│ Scan_UpdateStep() no longer called                              │
│ MEMS holds last position (or returns to center if implemented)  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Timing Diagram

```
Time (ms) →
0         10        20        30        40        50        60
│─────────┼─────────┼─────────┼─────────┼─────────┼─────────┤

GUI Event:
│ Click "Apply"
└─┐
  │
  ▼
Serial TX:
  ┌────────────────────┐
  │"SET X=200;Y=...\n" │
  └──┬─────────────────┘
     │ ~0.7ms @ 115200 baud
     ▼
BT Latency:
     ┌──────────────┐
     │ 10-50ms typ. │
     └──┬───────────┘
        │
        ▼
USART2 RX:
        ┌─┬─┬─┬─┐
        │S│E│T│ │...
        └─┴─┴─┴─┘
        │ <1ms processing
        ▼
Command Parse:
        ┌──────┐
        │ SET  │
        └──┬───┘
           │
           ▼
Hardware Ctrl:
           ┌─────────────┐
           │ PWM updated │
           └─┬───────────┘
             │ <10µs
             ▼
Physical:
             ┌───────────────────────────┐
             │ MEMS moves (100µs - 1ms)  │
             └───────────────────────────┘

Response TX:
             ┌──────┐
             │ OK:  │
             │ SET  │
             └──┬───┘
                │
                ▼
GUI Log:
                ┌────────────┐
                │ "< OK:SET" │
                └────────────┘

Total latency: 15-100ms (typical 20-30ms)
```

---

## File Dependency Graph

```
mems_metalens_gui.py
     │
     └──► pyserial (external library)

main.c
     ├──► bt_uart.h
     │       └──► bt_uart.c
     │               └──► hardware_control.h
     │
     └──► hardware_control.h
             └──► hardware_control.c
                     └──► STM32 HAL (TIM, UART, GPIO)

CubeMX Generated:
     ├──► stm32g4xx_hal.h
     ├──► stm32g4xx_it.c  (contains ISR callbacks)
     ├──► system_stm32g4xx.c
     └──► startup_stm32g474xx.s
```

---

## Memory Map (STM32G474)

```
0x0800 0000  ┌──────────────────────────────────┐
             │  Flash (512KB)                   │
             │  ┌────────────────────────────┐  │
             │  │ Vector Table               │  │
             │  ├────────────────────────────┤  │
             │  │ Main Code                  │  │
             │  │  - main()                  │  │
             │  │  - BT_ProcessLine()        │  │
             │  │  - Scan_UpdateStep()       │  │
             │  │  - HAL drivers             │  │
             │  ├────────────────────────────┤  │
             │  │ Constants (strings, etc.)  │  │
             │  └────────────────────────────┘  │
0x0807 FFFF  └──────────────────────────────────┘

0x2000 0000  ┌──────────────────────────────────┐
             │  SRAM1 (128KB)                   │
             │  ┌────────────────────────────┐  │
             │  │ Stack                      │  │
             │  ├────────────────────────────┤  │
             │  │ Heap                       │  │
             │  ├────────────────────────────┤  │
             │  │ Global Variables:          │  │
             │  │  - rx_line_buf[128]        │  │
             │  │  - current_x_amplitude     │  │
             │  │  - current_y_amplitude     │  │
             │  │  - scan_running            │  │
             │  │  - scan_step               │  │
             │  ├────────────────────────────┤  │
             │  │ HAL peripheral handles:    │  │
             │  │  - huart2                  │  │
             │  │  - htim1, htim2, htim3     │  │
             │  └────────────────────────────┘  │
0x2001 FFFF  └──────────────────────────────────┘

0x4000 0000  ┌──────────────────────────────────┐
             │  Peripherals (APB1/APB2)         │
             │  - USART2 @ 0x4000 4400          │
             │  - TIM1   @ 0x4001 2C00          │
             │  - TIM2   @ 0x4000 0000          │
             │  - TIM3   @ 0x4000 0400          │
             │  - GPIO   @ 0x4800 0000+         │
0x5FFF FFFF  └──────────────────────────────────┘
```

---

## Power Consumption Estimate

```
┌────────────────────────────────────────────────────────┐
│ Component        │ Mode      │ Current    │ Voltage    │
├──────────────────┼───────────┼────────────┼────────────┤
│ STM32G474        │ Run       │ ~80 mA     │ 3.3V       │
│ RN4678           │ Connected │ ~30 mA     │ 3.3V       │
│ MEMS Driver      │ Active    │ Varies     │ ±5V - ±15V │
│ LED Driver       │ Max       │ Varies     │ 3.3V - 12V │
├──────────────────┼───────────┼────────────┼────────────┤
│ Total (MCU+BT)   │           │ ~110 mA    │ 3.3V       │
│ Power (MCU+BT)   │           │ ~0.36 W    │            │
└────────────────────────────────────────────────────────┘

Battery Life (with 2000mAh LiPo @ 3.7V):
- MCU + Bluetooth only: ~18 hours
- Add MEMS/LED: Depends on driver power (typically 2-10 hours)
```

---

This architecture document provides a complete visual reference for understanding and presenting your MEMS metalens control system! 🎯
