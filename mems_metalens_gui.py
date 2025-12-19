import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import threading
import time


class MEMSMetaLensGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MEMS + Metalens Controller (RN4678 Bluetooth)")
        self.root.geometry("550x500")

        self.serial_port = None
        self.rx_thread = None
        self.running = False

        self._build_ui()
        self.refresh_ports()

    # ---------- UI BUILD ----------

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # --- Connection row ---
        conn_frame = ttk.LabelFrame(main, text="Bluetooth / Serial Connection")
        conn_frame.pack(fill=tk.X, pady=5)

        ttk.Label(conn_frame, text="Port:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(conn_frame, textvariable=self.port_var, width=25, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=5, pady=5)

        self.refresh_btn = ttk.Button(conn_frame, text="Refresh", command=self.refresh_ports)
        self.refresh_btn.grid(row=0, column=2, padx=5, pady=5)

        self.connect_btn = ttk.Button(conn_frame, text="Connect", command=self.toggle_connection)
        self.connect_btn.grid(row=0, column=3, padx=5, pady=5)

        # Connection status indicator
        self.status_label = ttk.Label(conn_frame, text="● Disconnected", foreground="red")
        self.status_label.grid(row=1, column=0, columnspan=4, sticky="w", padx=5, pady=2)

        # --- Control sliders ---
        control_frame = ttk.LabelFrame(main, text="MEMS / Metalens Control")
        control_frame.pack(fill=tk.X, pady=10)

        # X amplitude
        ttk.Label(control_frame, text="X Amplitude").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.x_var = tk.IntVar(value=128)
        self.x_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.x_var, command=self.on_slider_change)
        self.x_slider.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.x_label = ttk.Label(control_frame, text="128")
        self.x_label.grid(row=0, column=2, padx=5, pady=5)

        # Y amplitude
        ttk.Label(control_frame, text="Y Amplitude").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.y_var = tk.IntVar(value=128)
        self.y_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.y_var, command=self.on_slider_change)
        self.y_slider.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.y_label = ttk.Label(control_frame, text="128")
        self.y_label.grid(row=1, column=2, padx=5, pady=5)

        # Brightness
        ttk.Label(control_frame, text="LED Brightness").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.b_var = tk.IntVar(value=200)
        self.b_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.b_var, command=self.on_slider_change)
        self.b_slider.grid(row=2, column=1, sticky="ew", padx=5, pady=5)
        self.b_label = ttk.Label(control_frame, text="200")
        self.b_label.grid(row=2, column=2, padx=5, pady=5)

        control_frame.columnconfigure(1, weight=1)

        # --- Pattern controls ---
        pattern_frame = ttk.LabelFrame(main, text="Scan Control")
        pattern_frame.pack(fill=tk.X, pady=5)

        ttk.Label(pattern_frame, text="Pattern:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.pattern_var = tk.StringVar(value="RASTER")
        self.pattern_combo = ttk.Combobox(
            pattern_frame,
            textvariable=self.pattern_var,
            values=["RASTER", "STATIC_POINT", "LISSAJOUS"],
            state="readonly",
            width=15
        )
        self.pattern_combo.grid(row=0, column=1, padx=5, pady=5)

        self.apply_btn = ttk.Button(pattern_frame, text="Apply Settings", command=self.apply_settings)
        self.apply_btn.grid(row=0, column=2, padx=5, pady=5)

        self.start_btn = ttk.Button(pattern_frame, text="Start Scan", command=self.start_scan)
        self.start_btn.grid(row=1, column=0, padx=5, pady=5)

        self.stop_btn = ttk.Button(pattern_frame, text="Stop Scan", command=self.stop_scan)
        self.stop_btn.grid(row=1, column=1, padx=5, pady=5)

        # --- Log box ---
        log_frame = ttk.LabelFrame(main, text="Log")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = tk.Text(log_frame, height=8, state="disabled")
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # ---------- SERIAL HANDLING ----------

    def refresh_ports(self):
        """Refresh available COM ports, including Bluetooth SPP ports."""
        ports = serial.tools.list_ports.comports()
        port_names = [p.device for p in ports]
        
        # Display helpful port descriptions
        port_display = []
        for p in ports:
            desc = p.description if p.description else "Unknown"
            port_display.append(f"{p.device} - {desc}")
        
        self.port_combo["values"] = port_display
        if port_names and not self.port_var.get():
            self.port_var.set(port_display[0])
        
        self.log(f"Found {len(port_names)} port(s): {', '.join(port_names)}")

    def toggle_connection(self):
        if self.serial_port and self.serial_port.is_open:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        port_display = self.port_var.get()
        if not port_display:
            messagebox.showwarning("No port selected", "Please select a serial/Bluetooth COM port.")
            return
        
        # Extract actual port name (before the dash)
        port_name = port_display.split(' - ')[0]

        try:
            # Match STM32 firmware: 115200 baud, 8N1
            self.serial_port = serial.Serial(port_name, baudrate=115200, timeout=0.1)
            self.running = True
            
            # Start background thread to read responses
            self.rx_thread = threading.Thread(target=self._rx_worker, daemon=True)
            self.rx_thread.start()
            
            self.log(f"✓ Connected to {port_name}")
            self.connect_btn.config(text="Disconnect")
            self.status_label.config(text="● Connected", foreground="green")
            
            # Send a test message
            time.sleep(0.2)  # Give RN4678 time to settle
            
        except serial.SerialException as e:
            messagebox.showerror("Connection error", f"Could not open port {port_name}:\n{e}")
            self.serial_port = None
            self.log(f"✗ Connection failed: {e}", level="error")

    def disconnect(self):
        self.running = False
        if self.serial_port:
            port_name = self.serial_port.port
            self.serial_port.close()
            self.serial_port = None
            self.log(f"✓ Disconnected from {port_name}")
        
        if self.rx_thread:
            self.rx_thread.join(timeout=1.0)
            self.rx_thread = None
        
        self.connect_btn.config(text="Connect")
        self.status_label.config(text="● Disconnected", foreground="red")

    def _rx_worker(self):
        """Background thread to read responses from STM32."""
        while self.running and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting > 0:
                    line = self.serial_port.readline().decode('ascii', errors='ignore').strip()
                    if line:
                        self.root.after(0, lambda l=line: self.log(f"< {l}", level="response"))
            except Exception as e:
                self.root.after(0, lambda: self.log(f"RX error: {e}", level="error"))
                break
            time.sleep(0.05)

    def send_command(self, cmd: str):
        """Send a single ASCII command line to the STM32 via Bluetooth."""
        if not (self.serial_port and self.serial_port.is_open):
            self.log("✗ Not connected. Command not sent.", level="warn")
            messagebox.showwarning("Not connected", "Please connect to the device first.")
            return

        if not cmd.endswith("\n"):
            cmd += "\n"

        try:
            self.serial_port.write(cmd.encode("ascii"))
            self.log(f"> {cmd.strip()}")
        except serial.SerialException as e:
            self.log(f"✗ Serial error: {e}", level="error")
            self.disconnect()

    # ---------- CONTROL ACTIONS ----------

    def on_slider_change(self, _event=None):
        """Update label values live. We only send on Apply to avoid spamming."""
        self.x_label.config(text=str(int(self.x_var.get())))
        self.y_label.config(text=str(int(self.y_var.get())))
        self.b_label.config(text=str(int(self.b_var.get())))

    def apply_settings(self):
        """Send SET command with all current slider values and pattern."""
        x = int(self.x_var.get())
        y = int(self.y_var.get())
        b = int(self.b_var.get())
        pattern = self.pattern_var.get()

        # Protocol: SET X=120;Y=80;B=200;PATTERN=RASTER
        cmd = f"SET X={x};Y={y};B={b};PATTERN={pattern}"
        self.send_command(cmd)

    def start_scan(self):
        """Send START command to begin scanning."""
        self.send_command("START")
        self.log("▶ Scan started", level="info")

    def stop_scan(self):
        """Send STOP command to halt scanning."""
        self.send_command("STOP")
        self.log("■ Scan stopped", level="info")

    # ---------- LOGGING ----------

    def log(self, msg: str, level: str = "info"):
        """Add timestamped log entry to the log window."""
        self.log_text.config(state="normal")
        
        # Color-coded prefixes
        prefix_map = {
            "info": ("[ INFO ]", "black"),
            "warn": ("[ WARN ]", "orange"),
            "error": ("[ ERR  ]", "red"),
            "response": ("[ RX   ]", "blue"),
        }
        prefix, color = prefix_map.get(level, ("[ INFO ]", "black"))
        
        # Insert with timestamp
        timestamp = time.strftime("%H:%M:%S")
        full_msg = f"{timestamp} {prefix} {msg}\n"
        
        self.log_text.insert(tk.END, full_msg)
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = MEMSMetaLensGUI(root)
    root.mainloop()
