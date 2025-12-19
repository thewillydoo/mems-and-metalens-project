# Command Protocol Quick Reference

## Overview
ASCII text-based protocol over Bluetooth SPP (Serial Port Profile)
- Baud Rate: 115200
- Format: 8N1 (8 data bits, no parity, 1 stop bit)
- Line Terminator: `\n` (LF) or `\r\n` (CRLF)
- Character Encoding: ASCII

---

## Commands (GUI → STM32)

### SET - Configure Parameters
```
SET X=<0-255>;Y=<0-255>;B=<0-255>;PATTERN=<name>
```

**Parameters:**
- `X=<0-255>`: MEMS X-axis amplitude (0=min, 255=max deflection)
- `Y=<0-255>`: MEMS Y-axis amplitude (0=min, 255=max deflection)
- `B=<0-255>`: LED brightness (0=off, 255=max)
- `PATTERN=<name>`: Scan pattern (see below)

**Patterns:**
- `RASTER` - Line-by-line scanning (8×32 grid)
- `LISSAJOUS` - Figure-8 Lissajous curve (3:2 ratio)
- `STATIC_POINT` - Hold position at X,Y (no scanning)

**Examples:**
```
SET X=128;Y=128;B=200;PATTERN=RASTER
SET X=255;Y=0;B=100;PATTERN=STATIC_POINT
SET X=180;Y=180;B=255;PATTERN=LISSAJOUS
```

**Response:**
```
OK:SET
```

**Notes:**
- All parameters are optional; omitted values keep previous setting
- Order doesn't matter: `SET B=100;X=50` is valid
- Semicolons required between parameters

---

### START - Begin Scanning
```
START
```

Starts the scan pattern selected by last `SET` command.

**Example:**
```
START
```

**Response:**
```
OK:START
```

**Behavior:**
- Scan timer (TIM2) begins updating MEMS position at 1 kHz
- Pattern cycles continuously until `STOP` command
- MEMS positions scaled by X/Y amplitude values

---

### STOP - Halt Scanning
```
STOP
```

Stops the active scan pattern.

**Example:**
```
STOP
```

**Response:**
```
OK:STOP
```

**Behavior:**
- Scan timer stops
- MEMS may return to center (implementation-dependent)
- LED remains at last set brightness

---

## Responses (STM32 → GUI)

| Response | Meaning |
|----------|---------|
| `OK:SET` | Settings applied successfully |
| `OK:START` | Scan started |
| `OK:STOP` | Scan stopped |
| `ERR:UNKNOWN_CMD` | Invalid command received |

---

## Typical Usage Sequences

### Initial Setup
```
> SET X=128;Y=128;B=200;PATTERN=STATIC_POINT
< OK:SET
```

### Start Raster Scan
```
> SET X=200;Y=200;B=255;PATTERN=RASTER
< OK:SET
> START
< OK:START
```

### Adjust Brightness While Scanning
```
> SET B=100
< OK:SET
```
(Scan continues at new brightness)

### Change Pattern on the Fly
```
> SET PATTERN=LISSAJOUS
< OK:SET
```
(Must restart scan to see new pattern)

### Stop and Reset
```
> STOP
< OK:STOP
> SET X=128;Y=128;PATTERN=STATIC_POINT
< OK:SET
```

---

## Parameter Details

### X/Y Amplitude Scaling
```
Physical deflection = (Pattern_Position × Amplitude) / 255
```

**Example:**
- Pattern outputs X=255 (full range)
- Amplitude set to 128 (50%)
- Actual output: 255 × 128 / 255 = 128 (50% deflection)

This allows adjusting scan area without reprogramming patterns.

### Pattern Descriptions

#### RASTER
- 8 rows × 32 columns = 256 steps
- Scans left-to-right, top-to-bottom
- Update rate: 1 kHz → ~4 scans/second
- Typical use: Full-field imaging

#### LISSAJOUS  
- Continuous smooth curve (3:2 frequency ratio)
- Creates figure-8 pattern
- 628 steps (2π × 100 for smooth interpolation)
- Typical use: Calibration, uniform coverage

#### STATIC_POINT
- No scanning motion
- Holds MEMS at X,Y position
- Useful for: Testing, alignment, spot illumination

---

## Error Handling

### Invalid Command Format
```
> INVALID_COMMAND
< ERR:UNKNOWN_CMD
```

### No Response
Possible causes:
1. Bluetooth not connected
2. STM32 crashed or stuck
3. UART buffer overflow
4. Wrong baud rate

**Recovery:**
- Disconnect and reconnect Bluetooth
- Power cycle STM32
- Verify RN4678 configuration

---

## Implementation Notes

### Buffer Sizes
- RX line buffer: 128 bytes
- Commands should be < 100 bytes for safety

### Timing Constraints
- Command processing: ~1 ms
- Bluetooth latency: 10-50 ms typical
- Total GUI → action latency: 15-100 ms

### Interrupt Priorities
```
USART2 RX:    Priority 5 (preempts user code)
TIM2 Scan:    Priority 6 (lower than UART)
```

Ensures commands are never dropped during scanning.

---

## Extension Ideas

### Add GET Command
```
> GET STATUS
< X=128;Y=128;B=200;PATTERN=RASTER;SCANNING=1
```

### Add Calibration
```
> CAL X
< OK:CAL (sweeps X-axis for measurement)
```

### Add Error Codes
```
< ERR:PARAM_OUT_OF_RANGE
< ERR:INVALID_PATTERN
```

### Add Telemetry
```
< TELEMETRY:X=120;Y=80;TEMP=45
```
(Periodic status updates)

---

## Python Example

```python
import serial
import time

ser = serial.Serial('COM5', 115200, timeout=0.5)

# Configure and start
ser.write(b"SET X=200;Y=200;B=255;PATTERN=RASTER\n")
time.sleep(0.1)
print(ser.readline().decode())  # OK:SET

ser.write(b"START\n")
time.sleep(0.1)
print(ser.readline().decode())  # OK:START

# Scan for 5 seconds
time.sleep(5)

# Stop
ser.write(b"STOP\n")
time.sleep(0.1)
print(ser.readline().decode())  # OK:STOP

ser.close()
```

---

## Testing Without Hardware

Use the provided `test_bluetooth.py`:
```bash
python test_bluetooth.py
```

Select **Interactive Mode** to manually send commands and see responses.

---

## Protocol Comparison

| Protocol | Our Choice | Alternative |
|----------|------------|-------------|
| Format | ASCII text | Binary |
| Pros | Human-readable, debuggable | Compact, faster |
| Cons | Larger packets | Needs parser library |
| Verdict | ✓ Best for class project/debugging | Better for production |

For CDR presentation, ASCII protocol makes live demos easier to explain.

---

## Oscilloscope Verification

To verify command reception:
1. Connect scope to USART2 RX (PA3)
2. Trigger on falling edge
3. Send command from GUI
4. Should see:
   - Start bit (low)
   - 8 data bits (LSB first)
   - Stop bit (high)
   - Baud: 115200 → ~8.68 µs/bit

Example for 'S' (0x53 = 0b01010011):
```
Start│0│1│1│0│0│1│0│1│Stop
```

---

For more details, see:
- `README.md` - Full system documentation
- `bt_uart.c` - Command parser implementation
- `hardware_control.c` - Pattern generation code

Happy hacking! 🚀
