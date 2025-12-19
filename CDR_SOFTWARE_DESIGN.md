# Software/Firmware Design - CDR Supplement

## Control Logic

### Firmware uses interrupt-driven control logic:

#### **UART Interrupt Handler**
- **Priority:** High priority compared to other tasks
- **Trigger:** Fires on every byte received
- **Function:** `BT_UART_RxCallback()` (called from `HAL_UART_RxCpltCallback()`)
- **Operation:**
  - Buffers incoming data byte-by-byte
  - Checks for command completion (newline character)
  - Triggers command parsing when full line received
  - Execution window: <10 µs per byte
- **Context:** ISR (Interrupt Service Routine) context - must be fast and non-blocking

#### **Timer Interrupt**
- **Frequency:** 1 kHz (1 millisecond period)
- **Priority:** Lower than UART (allows command reception to preempt scan updates)
- **Function:** `HAL_TIM_PeriodElapsedCallback()` → `Scan_UpdateStep()`
- **Operation:**
  - Calculates next scan position based on selected pattern
  - Updates MEMS X/Y PWM outputs
  - Increments and wraps scan step counter
  - Only executes when `scan_running` flag is set
- **Execution time:** ~50 µs per update
- **Context:** ISR context - time-critical for smooth scanning

#### **Main Loop**
- **Priority:** Lowest (background task)
- **Operation:** Runs continuously until program stopped
- **Current implementation:** Empty loop (all work done in interrupts)
- **Potential uses:**
  - Sensor polling (if feedback sensors added)
  - Status LED blinking
  - Watchdog timer refresh
  - Low-priority diagnostics
  - Non-time-critical logging

---

## Communication Protocol

### **Protocol Type:** ASCII Text-Based, Human-Readable

#### **Command Format:**
```
<COMMAND> [<PARAM>=<VALUE>[;<PARAM>=<VALUE>]...]\n

Examples:
SET X=200;Y=150;B=255;PATTERN=RASTER\n
START\n
STOP\n
```

#### **Response Format:**
```
<STATUS>:<COMMAND>\r\n

Examples:
OK:SET\r\n
OK:START\r\n
OK:STOP\r\n
ERR:UNKNOWN_CMD\r\n
```

#### **Supported Commands:**

| Command | Parameters | Description | Response |
|---------|-----------|-------------|----------|
| `SET` | X, Y, B, PATTERN | Configure scan parameters | `OK:SET` or `ERR:...` |
| `START` | None | Begin scanning pattern | `OK:START` |
| `STOP` | None | Halt scanning | `OK:STOP` |

#### **Parameter Specifications:**

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `X` | uint8_t | 0-255 | MEMS X-axis amplitude (0=min, 255=max deflection) |
| `Y` | uint8_t | 0-255 | MEMS Y-axis amplitude (0=min, 255=max deflection) |
| `B` | uint8_t | 0-255 | LED brightness (0=off, 255=full brightness) |
| `PATTERN` | string | max 15 chars | Scan pattern: "RASTER", "LISSAJOUS", "STATIC_POINT" |

#### **Protocol Properties:**
- **Transport:** UART @ 115200 baud, 8N1, over Bluetooth SPP
- **Terminator:** `\n` (line feed) for commands, `\r\n` (CRLF) for responses
- **Maximum command length:** 128 bytes (buffer size)
- **Parsing method:** String search with `strstr()` and `sscanf()`
- **Error handling:** Invalid commands return `ERR:UNKNOWN_CMD`, invalid values clamped to range
- **Extensibility:** Easy to add new commands by adding cases in `BT_ProcessLine()`
- **Bidirectional:** Request-response pattern with acknowledgment
- **Debugging:** Human-readable format allows testing with serial terminal

#### **Timing Characteristics:**
- Command parsing: <500 µs (STM32 processing)
- UART transmission @ 115200 baud: ~0.087 ms per byte
- Typical command (60 bytes): ~5 ms transmission time
- Bluetooth SPP latency: 10-50 ms (typical 20-30 ms)
- **Total end-to-end latency:** 15-100 ms (GUI button press → hardware response)

---

## Data Structures

### **1. Command Reception Buffer:**
```c
static uint8_t  rx_byte;              // Single byte buffer for UART ISR
static char     rx_line_buf[128];     // Line buffer for complete commands
static uint16_t rx_line_pos = 0;      // Current write position in buffer
```

**Purpose:** Store incoming command characters until newline received

**Design rationale:**
- `rx_byte` - Single byte for HAL UART interrupt, minimizes ISR overhead
- `rx_line_buf[128]` - Sufficient for longest expected command (~60 bytes typical)
- `static` - Persistent across function calls, no dynamic allocation (embedded best practice)
- `rx_line_pos` - Tracks buffer fill level, enables overflow detection

**Buffer management:**
- Characters appended on each UART interrupt
- On newline: null-terminate, process, reset position to 0
- Overflow protection: stops accepting chars when buffer full (position >= 127)

---

### **2. Hardware State Variables:**
```c
static uint8_t current_x_amplitude = 128;     // Center position default
static uint8_t current_y_amplitude = 128;     // Center position default
static uint8_t current_brightness = 200;      // Moderate brightness default
static char current_pattern[16] = "RASTER";   // Default pattern
```

**Purpose:** Track current hardware configuration for scan calculations

**Design rationale:**
- `static` - Persistent state across function calls
- `uint8_t` - 8-bit values match PWM resolution and command parameters
- `current_pattern[16]` - String storage for pattern name (max 15 chars + null)
- Default values - System starts in known safe state (center position, moderate brightness)

**Usage:**
- Read by `Scan_UpdateStep()` to scale pattern positions
- Written by `BT_HandleSet()` when SET command received
- Amplitude values act as scaling factors: `output = (pattern_pos × amplitude) / 255`

---

### **3. Scan State Variables:**
```c
static volatile uint8_t scan_running = 0;     // Boolean: 0=stopped, 1=running
static uint16_t scan_step = 0;                // Current step in pattern (0-255 or 0-627)
static const uint16_t RASTER_STEPS = 256;     // Pattern size constant
```

**Purpose:** Manage scan pattern execution state

**Design rationale:**
- `volatile` on `scan_running` - Accessed in both ISR (timer) and main context (commands)
  - Compiler cannot optimize away reads
  - Ensures memory visibility across contexts
- `scan_step` - Tracks position within pattern sequence
  - Wraps around when reaching pattern-specific maximum
  - `uint16_t` supports patterns up to 65535 steps
- `const` on `RASTER_STEPS` - Compile-time constant, stored in flash not RAM
  - Could be made configurable for different resolutions

**State machine:**
```
scan_running = 0 → STOPPED (TIM2 interrupt disabled or scan_step not advancing)
scan_running = 1 → RUNNING (TIM2 ISR calls Scan_UpdateStep() each millisecond)
```

---

### **4. Peripheral Handles (External):**
```c
extern UART_HandleTypeDef huart2;    // USART2 for Bluetooth communication
extern TIM_HandleTypeDef htim1;      // Timer 1 for MEMS X/Y PWM
extern TIM_HandleTypeDef htim2;      // Timer 2 for scan timing (1 kHz)
extern TIM_HandleTypeDef htim3;      // Timer 3 for LED PWM
```

**Purpose:** Access STM32 HAL peripheral structures (defined in CubeMX-generated code)

**Design rationale:**
- `extern` - Declared elsewhere (main.c or peripheral init files)
- HAL structures contain:
  - Hardware register pointers
  - Configuration parameters (baud rate, timer period, etc.)
  - State flags
- Used by HAL functions: `HAL_UART_Transmit()`, `__HAL_TIM_SET_COMPARE()`, etc.

---

### **5. Pattern-Specific Constants:**
```c
// Raster pattern
const uint16_t RASTER_STEPS = 256;          // 32 columns × 8 rows
const uint8_t RASTER_COLS = 32;
const uint8_t RASTER_ROWS = 8;

// Lissajous pattern  
const uint16_t LISSAJOUS_STEPS = 628;       // 2π × 100 for smooth curve
const float LISSAJOUS_X_FREQ = 3.0f;        // X frequency multiplier
const float LISSAJOUS_Y_FREQ = 2.0f;        // Y frequency multiplier (3:2 ratio)
```

**Purpose:** Define pattern-specific parameters

**Design rationale:**
- `const` - Stored in flash memory, saves RAM
- Named constants - Self-documenting, easy to modify
- Lissajous 628 steps - Chosen to give smooth curve (100 samples per radian × 2π)
- Frequency ratio 3:2 - Creates figure-8 pattern (3 X oscillations per 2 Y oscillations)

---

## Memory Usage Summary

### **RAM (SRAM) Usage:**
```
Static variables:
- rx_line_buf[128]:         128 bytes
- rx_byte:                  1 byte
- rx_line_pos:              2 bytes
- current_x_amplitude:      1 byte
- current_y_amplitude:      1 byte
- current_brightness:       1 byte
- current_pattern[16]:      16 bytes
- scan_running:             1 byte
- scan_step:                2 bytes
- Local variables (stack):  ~100 bytes (approximate)
═══════════════════════════════════════
Total firmware RAM:         ~250 bytes

STM32G474RET6 SRAM: 128 KB → 0.2% usage
Plenty of headroom for future features!
```

### **Flash (Program Memory) Usage:**
```
Firmware code:              ~10-15 KB (depends on optimization)
HAL library:                ~20-30 KB (only used functions linked)
String constants:           ~1 KB
═══════════════════════════════════════
Total estimated:            ~30-50 KB

STM32G474RET6 Flash: 512 KB → 6-10% usage
```

---

## Design Justifications

### **Why ASCII Protocol Instead of Binary?**
✅ **Human-readable** - Can debug with any serial terminal  
✅ **Flexible** - Easy to add parameters, change order  
✅ **Self-documenting** - Commands describe themselves  
❌ **Larger packet size** - ~60 bytes vs ~10 bytes binary (acceptable trade-off for 115200 baud)

### **Why Interrupt-Driven Instead of Polling?**
✅ **Responsive** - Commands processed immediately  
✅ **Efficient** - CPU sleeps between events  
✅ **Real-time** - Timer guarantees 1 kHz scan updates  
✅ **Concurrent** - Commands can arrive during scanning

### **Why Static Buffers Instead of Dynamic Allocation?**
✅ **Deterministic** - No malloc() failure or fragmentation  
✅ **Fast** - No allocation overhead  
✅ **Embedded best practice** - Avoid heap in interrupt-heavy systems  
✅ **Safety** - No memory leaks possible

### **Why 1 kHz Scan Rate?**
✅ **Fast enough** - Supports 15+ fps for small patterns  
✅ **Not too fast** - MEMS mirrors have mechanical inertia (typically 1-10 kHz response)  
✅ **Adjustable** - Easy to change TIM2 period in CubeMX  
✅ **Headroom** - Only 5% CPU usage, leaves room for other tasks

---

This completes your **Software/Firmware Design** section with all required details! 🎯
