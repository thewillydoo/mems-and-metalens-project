"""
MEMS Metalens Test Script
Quick command-line tool for testing Bluetooth connection without GUI
"""

import serial
import serial.tools.list_ports
import sys
import time


def list_ports():
    """List all available COM ports."""
    ports = serial.tools.list_ports.comports()
    print("\n=== Available COM Ports ===")
    for i, p in enumerate(ports):
        print(f"{i+1}. {p.device} - {p.description}")
    return [p.device for p in ports]


def test_connection(port, baudrate=115200):
    """Test basic connection to STM32."""
    print(f"\n=== Testing {port} at {baudrate} baud ===")
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        print("✓ Port opened successfully")
        
        # Test commands
        commands = [
            "SET X=128;Y=128;B=200;PATTERN=STATIC_POINT",
            "START",
            "STOP",
        ]
        
        for cmd in commands:
            print(f"\nSending: {cmd}")
            ser.write((cmd + "\n").encode('ascii'))
            time.sleep(0.2)
            
            # Read response
            if ser.in_waiting > 0:
                response = ser.readline().decode('ascii', errors='ignore').strip()
                print(f"Received: {response}")
            else:
                print("(no response)")
        
        ser.close()
        print("\n✓ Test complete")
        
    except serial.SerialException as e:
        print(f"✗ Serial error: {e}")
        return False
    
    return True


def interactive_mode(port, baudrate=115200):
    """Interactive command sender."""
    print(f"\n=== Interactive Mode: {port} ===")
    print("Type commands (or 'exit' to quit):")
    print("Examples:")
    print("  SET X=255;Y=0;B=100;PATTERN=RASTER")
    print("  START")
    print("  STOP\n")
    
    try:
        ser = serial.Serial(port, baudrate, timeout=0.1)
        
        while True:
            cmd = input("> ").strip()
            
            if cmd.lower() == 'exit':
                break
            
            if not cmd:
                continue
            
            ser.write((cmd + "\n").encode('ascii'))
            time.sleep(0.1)
            
            # Check for response
            if ser.in_waiting > 0:
                response = ser.readline().decode('ascii', errors='ignore').strip()
                print(f"< {response}")
        
        ser.close()
        print("Disconnected.")
        
    except serial.SerialException as e:
        print(f"✗ Serial error: {e}")
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        ser.close()


def main():
    print("=" * 50)
    print("MEMS Metalens Bluetooth Test Tool")
    print("=" * 50)
    
    # List ports
    ports = list_ports()
    
    if not ports:
        print("\n✗ No COM ports found. Is the Bluetooth device paired?")
        sys.exit(1)
    
    # Select port
    print("\nSelect port number (or Enter for first):")
    choice = input("> ").strip()
    
    if choice.isdigit() and 1 <= int(choice) <= len(ports):
        port = ports[int(choice) - 1]
    else:
        port = ports[0]
    
    print(f"\nUsing: {port}")
    
    # Test or interactive?
    print("\nMode:")
    print("1. Quick test (send test commands)")
    print("2. Interactive (type commands manually)")
    mode = input("> ").strip()
    
    if mode == "2":
        interactive_mode(port)
    else:
        test_connection(port)


if __name__ == "__main__":
    main()
