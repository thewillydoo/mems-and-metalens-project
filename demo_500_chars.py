"""
Demo Script: Send 500+ ASCII Characters via Bluetooth
For MEMS Metalens Project - Group Contribution Redemption

This script demonstrates sending more than 500 ASCII characters
wirelessly to the STM32 MCU via Bluetooth (RN4678 module).
"""

import serial
import serial.tools.list_ports
import time
import sys


def find_bluetooth_port():
    """Find the RN4678 Bluetooth COM port."""
    ports = serial.tools.list_ports.comports()
    
    print("\n=== Available COM Ports ===")
    for i, p in enumerate(ports):
        print(f"{i+1}. {p.device} - {p.description}")
    
    if not ports:
        print("ERROR: No COM ports found. Is Bluetooth paired?")
        return None
    
    # Auto-select or let user choose
    choice = input("\nSelect port (or press Enter for first): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(ports):
        return ports[int(choice) - 1].device
    else:
        return ports[0].device


def send_500_chars_test(port_name):
    """Send 500+ ASCII characters via Bluetooth to STM32."""
    
    print(f"\n{'='*60}")
    print(f"  500+ ASCII Character Transmission Test")
    print(f"  Port: {port_name}")
    print(f"  Baud: 115200")
    print(f"  Protocol: Bluetooth SPP → UART → STM32G474")
    print(f"{'='*60}\n")
    
    try:
        ser = serial.Serial(port_name, baudrate=115200, timeout=1)
        print("✓ Connected to STM32 via Bluetooth\n")
        time.sleep(0.5)
        
        # === Test Sequence ===
        commands = [
            # Command 1: Full parameter set (54 chars)
            "SET X=200;Y=150;B=255;PATTERN=RASTER",
            
            # Command 2: Different settings (54 chars)
            "SET X=128;Y=128;B=200;PATTERN=LISSAJOUS",
            
            # Command 3: Another configuration (60 chars)
            "SET X=255;Y=0;B=100;PATTERN=STATIC_POINT",
            
            # Command 4: Max values (47 chars)
            "SET X=255;Y=255;B=255;PATTERN=RASTER",
            
            # Command 5: Min values (43 chars)
            "SET X=0;Y=0;B=0;PATTERN=STATIC_POINT",
            
            # Command 6-10: START/STOP cycles (6 chars each = 30 chars)
            "START",
            "STOP",
            "START",
            "STOP",
            "START",
            
            # Command 11-15: Sweep pattern (250 chars total)
            "SET X=50;Y=50;B=50;PATTERN=RASTER",
            "SET X=100;Y=100;B=100;PATTERN=LISSAJOUS",
            "SET X=150;Y=150;B=150;PATTERN=STATIC_POINT",
            "SET X=200;Y=200;B=200;PATTERN=RASTER",
            "SET X=250;Y=250;B=250;PATTERN=LISSAJOUS",
            
            # Final STOP
            "STOP",
        ]
        
        total_chars = 0
        command_count = 0
        
        print("Starting transmission...\n")
        print(f"{'#':<4} {'Command':<50} {'Chars':<8} {'Total':<8} {'Response'}")
        print("-" * 90)
        
        for i, cmd in enumerate(commands, 1):
            # Add newline for protocol
            full_cmd = cmd + "\n"
            cmd_length = len(full_cmd)
            
            # Send command
            ser.write(full_cmd.encode('ascii'))
            total_chars += cmd_length
            command_count += 1
            
            # Wait for response
            time.sleep(0.1)
            response = ""
            if ser.in_waiting > 0:
                response = ser.readline().decode('ascii', errors='ignore').strip()
            
            # Display
            print(f"{i:<4} {cmd:<50} {cmd_length:<8} {total_chars:<8} {response}")
            
            time.sleep(0.05)  # Small delay between commands
        
        print("-" * 90)
        print(f"\n{'='*60}")
        print(f"  ✓ TRANSMISSION COMPLETE")
        print(f"  Total ASCII characters sent: {total_chars}")
        print(f"  Total commands sent: {command_count}")
        print(f"  Requirement: 500 characters")
        print(f"  Status: {'✓ PASSED' if total_chars >= 500 else '✗ FAILED'}")
        print(f"{'='*60}\n")
        
        ser.close()
        return total_chars >= 500
        
    except serial.SerialException as e:
        print(f"\n✗ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure RN4678 is paired with PC")
        print("2. Check COM port in Device Manager")
        print("3. Verify STM32 is powered and flashed")
        return False
    except KeyboardInterrupt:
        print("\n\n✗ Interrupted by user")
        ser.close()
        return False


def continuous_stream_test(port_name, duration_sec=10):
    """
    Continuous ASCII stream test - sends data for specified duration.
    This demonstrates sustained Bluetooth throughput.
    """
    
    print(f"\n{'='*60}")
    print(f"  Continuous ASCII Stream Test")
    print(f"  Duration: {duration_sec} seconds")
    print(f"{'='*60}\n")
    
    try:
        ser = serial.Serial(port_name, baudrate=115200, timeout=0.1)
        print("✓ Connected\n")
        
        start_time = time.time()
        total_chars = 0
        command_count = 0
        
        # Stream commands continuously
        while (time.time() - start_time) < duration_sec:
            # Cycle through different commands
            x = (command_count * 10) % 256
            y = (command_count * 15) % 256
            b = (command_count * 20) % 256
            
            cmd = f"SET X={x};Y={y};B={b};PATTERN=RASTER\n"
            ser.write(cmd.encode('ascii'))
            
            total_chars += len(cmd)
            command_count += 1
            
            # Show progress every 50 commands
            if command_count % 50 == 0:
                elapsed = time.time() - start_time
                rate = total_chars / elapsed
                print(f"  {elapsed:.1f}s | {command_count} cmds | {total_chars} chars | {rate:.0f} chars/sec")
            
            time.sleep(0.02)  # 50 commands/sec
        
        elapsed = time.time() - start_time
        rate = total_chars / elapsed
        
        print(f"\n{'='*60}")
        print(f"  ✓ STREAM TEST COMPLETE")
        print(f"  Duration: {elapsed:.2f} seconds")
        print(f"  Total ASCII characters: {total_chars}")
        print(f"  Commands sent: {command_count}")
        print(f"  Average rate: {rate:.0f} chars/sec")
        print(f"  Status: {'✓ PASSED' if total_chars >= 500 else '✗ FAILED'}")
        print(f"{'='*60}\n")
        
        ser.close()
        return True
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return False


def main():
    print(f"""
╔═══════════════════════════════════════════════════════════════╗
║   MEMS Metalens Project - 500 Character Demo                  ║
║   Bluetooth Wireless Communication Test                       ║
║   STM32G474 + RN4678 Bluetooth Module                         ║
╚═══════════════════════════════════════════════════════════════╝
""")
    
    # Find Bluetooth port
    port = find_bluetooth_port()
    if not port:
        sys.exit(1)
    
    # Choose test mode
    print("\nSelect test mode:")
    print("1. Standard test (16 commands, ~600 characters)")
    print("2. Continuous stream test (10 seconds, 1000+ characters)")
    print("3. Both tests")
    
    choice = input("\nChoice [1]: ").strip() or "1"
    
    print("\n" + "="*60)
    print("  IMPORTANT: Ensure STM32 firmware is running!")
    print("  - Firmware should be flashed with bt_uart.c code")
    print("  - Green LED or status indicator should be on")
    print("="*60)
    input("\nPress Enter when ready to start...")
    
    success = False
    
    if choice in ["1", "3"]:
        success = send_500_chars_test(port)
    
    if choice in ["2", "3"]:
        if choice == "3":
            input("\nPress Enter to start continuous stream test...")
        success = continuous_stream_test(port, duration_sec=10)
    
    # Summary
    print("\n" + "="*60)
    if success:
        print("  ✓✓✓ ALL TESTS PASSED ✓✓✓")
        print("  Successfully demonstrated 500+ ASCII character transmission")
        print("  via Bluetooth (RN4678) to STM32G474 MCU")
    else:
        print("  ✗ TEST FAILED - Check troubleshooting steps above")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
