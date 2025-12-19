# RN4678 Bluetooth Module - Quick Reference

## Pin Configuration (for STM32 Integration)

```
RN4678 Module         STM32G474
─────────────────────────────────
Pin 1  - GND      →   GND
Pin 2  - VCC      →   3.3V (regulated, max 50mA)
Pin 3  - TX       →   USART2_RX (PA3)
Pin 4  - RX       →   USART2_TX (PA2)
Pin 5  - RTS      →   (optional) USART2_RTS
Pin 6  - CTS      →   (optional) USART2_CTS
Pin 7  - RESET    →   (optional) GPIO output
Pin 8  - STAT     →   (optional) GPIO input (connection status)
```

## Initial Configuration Commands

### Connect via USB-UART adapter first
Baud: 115200, 8N1

### Enter Command Mode
```
$$$
```
Response: `CMD`

### Configure Device
```
SN,METALENS_AR          # Set name to "METALENS_AR"
SS,C0                   # Enable SPP profile only
SU,115200               # Set baud to 115200
ST,0                    # Disable config timeout
SM,6                    # Auto-connect mode
R,1                     # Reboot
```

### Exit Command Mode (if needed)
```
---
```

## Status LED Meanings

| Pattern | Status |
|---------|--------|
| Fast blink (~10 Hz) | Discoverable, not connected |
| Slow blink (~1 Hz) | Attempting to reconnect |
| Solid ON | Connected to host |

## Default Settings
- Baud: 115200
- PIN: 1234
- Device Name: RN4678-xxxx (change with SN command)
- Profile: SPP (Serial Port Profile)

## Advanced Configuration (optional)

### Set Auto-Connect to Last Device
```
SR,Z                    # Auto-reconnect to last device
SM,6                    # Pairing mode 6
```

### Enable Low Power Mode
```
SW,8000                 # Wake on UART RX
```

### Factory Reset
```
SF,1                    # Factory reset
R,1                     # Reboot
```

## PC Pairing (Windows)

1. **Settings** → **Bluetooth & devices** → **Add device**
2. Select **Bluetooth**
3. Choose **METALENS_AR** from list
4. Enter PIN: **1234** (if prompted)
5. Wait for pairing confirmation
6. Check **Device Manager** → **Ports (COM & LPT)**
7. Note "Standard Serial over Bluetooth link (COM**X**)"
8. Use COM**X** in Python GUI

## Troubleshooting

### Can't enter command mode
- Wait 1 second before/after sending `$$$`
- No newline after `$$$`
- Try power cycling module

### Can't find device on PC
- Check VCC is stable 3.3V
- Verify TX/RX are not swapped
- Hold RESET low for 100ms to force reset
- Check status LED is blinking

### Connection drops frequently
- Check power supply ripple
- Add decoupling capacitor (10µF) near VCC pin
- Reduce distance between RN4678 and PC
- Check for RF interference

### No response from STM32
- Verify baud rate matches (115200)
- Confirm TX → RX, RX → TX (crossover)
- Test with terminal program first
- Check STM32 UART is initialized before BT_Init()

## Data Mode vs Command Mode

| Mode | Entry | Description |
|------|-------|-------------|
| **Data Mode** | Default after boot | All data passed through to UART transparently |
| **Command Mode** | Send `$$$` | Accept configuration commands (SN, SS, etc.) |

**For normal operation**: Stay in Data Mode. STM32 sends/receives data directly.

## AT Command Reference (Common)

| Command | Description | Example |
|---------|-------------|---------|
| `SN,<name>` | Set device name | `SN,MY_DEVICE` |
| `SS,<profile>` | Set service profile | `SS,C0` (SPP only) |
| `SU,<baud>` | Set UART baud | `SU,115200` |
| `D` | Display settings | `D` |
| `R,1` | Reboot | `R,1` |
| `SF,1` | Factory reset | `SF,1` |

Full command reference: [Microchip RN4678 Datasheet](https://www.microchip.com/wwwproducts/en/RN4678)

## Hardware Notes

- Operating voltage: 3.15V - 3.45V (3.3V nominal)
- Current draw: ~30 mA (connected), ~5 mA (idle)
- Range: ~10-15m (Class 2 Bluetooth)
- Antenna: Integrated chip antenna (no external antenna needed)
- Temperature: -40°C to +85°C

## From STM32: Optional Auto-Config Function

Add to `main.c` if you want firmware to configure RN4678:

```c
void RN4678_ConfigureModule(void)
{
    // Toggle RESET pin if connected
    // HAL_GPIO_WritePin(BT_RESET_GPIO_Port, BT_RESET_Pin, GPIO_PIN_RESET);
    // HAL_Delay(100);
    // HAL_GPIO_WritePin(BT_RESET_GPIO_Port, BT_RESET_Pin, GPIO_PIN_SET);
    // HAL_Delay(1000);
    
    // Enter command mode
    BT_SendString("$$$");
    HAL_Delay(300);
    
    // Configure
    BT_SendString("SN,METALENS_AR\r");
    HAL_Delay(100);
    BT_SendString("SS,C0\r");
    HAL_Delay(100);
    BT_SendString("SU,115200\r");
    HAL_Delay(100);
    
    // Reboot to apply
    BT_SendString("R,1\r");
    HAL_Delay(2000);
}
```

Call once during first boot, then comment out for normal operation.
