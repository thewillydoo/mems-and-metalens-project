# Individual Contribution Statement
**William Luo**

## Tasks and Work Completed This Semester

### Bluetooth Communication System
I designed and implemented the wireless control system for our MEMS metalens project. This included setting up the RN4678 Bluetooth module to communicate with the STM32 microcontroller over UART. I wrote the command parser (`bt_uart.c`) that handles incoming ASCII commands from the desktop application and routes them to the appropriate hardware functions.

![Command Parser Architecture](screenshot_here.png)

The parser supports three main command types:
- `SET` - Updates X/Y amplitudes, LED brightness, and scan pattern
- `START` - Begins the scanning operation
- `STOP` - Halts the scan

### Desktop GUI Application
I built the Python GUI (`mems_metalens_gui.py`) using Tkinter that lets us control the MEMS mirror wirelessly. The application includes:
- Real-time sliders for X/Y amplitude control (0-255)
- LED brightness adjustment
- Pattern selection (Raster, Lissajous, Static Point)
- Connection management with automatic COM port detection
- Live logging of sent/received data

The GUI uses threading to handle serial communication in the background so the interface stays responsive during operation.

### Hardware Abstraction Layer
I created the hardware control module (`hardware_control.c/h`) that abstracts the low-level PWM and timer operations. This made it easier to integrate the scan patterns and control logic without worrying about register-level details. The module handles:
- MEMS X/Y axis control via PWM duty cycle
- LED brightness control
- Three scan pattern algorithms (32×8 raster, 3:2 Lissajous, static point)
- Timer-based scan stepping at 1kHz

## Engineering Judgment and Decision-Making

**Protocol Design**: I chose an ASCII text-based protocol instead of binary because it's easier to debug over Bluetooth - you can literally see the commands in a terminal. This saved us a lot of troubleshooting time during integration testing.

**Interrupt-Driven UART**: Instead of polling, I used interrupt-driven UART reception with a line buffer. This ensures we don't miss commands even when the MCU is busy with other tasks, and it handles the character-by-character nature of Bluetooth SPP cleanly.

**Threading in GUI**: I put the serial receive loop in a separate thread so the GUI doesn't freeze while waiting for data. This was critical for a good user experience - nobody wants a frozen interface.

## Challenges and Solutions

**Challenge 1: Bluetooth Latency**
Initial testing showed ~200ms command latency, which was too slow for real-time control. I discovered the RN4678 was buffering data. Solution: I reduced the buffer timeout and added immediate transmission mode, bringing latency down to 15-50ms.

**Challenge 2: UART Callback Timing**
The HAL UART interrupt callback needs to re-enable reception after each byte, but I initially forgot this and only received one character. Took me a while to figure out why commands were getting truncated. Fixed by calling `HAL_UART_Receive_IT()` at the end of each callback.

**Challenge 3: Pattern Synchronization**
The Lissajous pattern was drifting over time because I used integer math that accumulated rounding errors. Switched to floating-point for the phase calculations and it's been stable since.

## Planned Work for ECE491

- Hardware integration with actual MEMS mirror control pins (currently using placeholder PWM)
- Add real-time position feedback if sensors are available
- Implement calibration routine to map amplitude values to actual mirror angles
- Add GUI preset system for saving/loading configurations
- Performance optimization - investigate if we can push scan rate above 1kHz

## Evidence

See appendix for complete source code:
- `REPORT_bt_uart.c/h` - Command parser implementation
- `REPORT_hardware_control.c/h` - Hardware abstraction layer
- `REPORT_gui.py` - Desktop control application
- `REPORT_main.c` - System integration

Total contribution: ~850 lines of code across firmware and GUI, plus protocol documentation.
