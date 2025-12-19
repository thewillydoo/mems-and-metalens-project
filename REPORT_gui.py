# mems_metalens_gui.py
# Author: William Luo
# Python GUI for wireless MEMS control via Bluetooth

import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import threading
import time


class MEMSMetaLensGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MEMS Metalens Controller")
        self.root.geometry("550x500")

        self.serial_port = None
        self.rx_thread = None
        self.running = False

        self._build_ui()
        self.refresh_ports()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        conn_frame = ttk.LabelFrame(main, text="Bluetooth Connection")
        conn_frame.pack(fill=tk.X, pady=5)

        ttk.Label(conn_frame, text="Port:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(conn_frame, textvariable=self.port_var, width=25, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=5, pady=5)

        self.refresh_btn = ttk.Button(conn_frame, text="Refresh", command=self.refresh_ports)
        self.refresh_btn.grid(row=0, column=2, padx=5, pady=5)

        self.connect_btn = ttk.Button(conn_frame, text="Connect", command=self.toggle_connection)
        self.connect_btn.grid(row=0, column=3, padx=5, pady=5)

        self.status_label = ttk.Label(conn_frame, text="● Disconnected", foreground="red")
        self.status_label.grid(row=1, column=0, columnspan=4, sticky="w", padx=5, pady=2)

        control_frame = ttk.LabelFrame(main, text="MEMS Control")
        control_frame.pack(fill=tk.X, pady=10)

        ttk.Label(control_frame, text="X Amplitude").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.x_var = tk.IntVar(value=128)
        self.x_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.x_var, command=self.on_slider_change)
        self.x_slider.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.x_label = ttk.Label(control_frame, text="128")
        self.x_label.grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(control_frame, text="Y Amplitude").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.y_var = tk.IntVar(value=128)
        self.y_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.y_var, command=self.on_slider_change)
        self.y_slider.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.y_label = ttk.Label(control_frame, text="128")
        self.y_label.grid(row=1, column=2, padx=5, pady=5)

        ttk.Label(control_frame, text="LED Brightness").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.b_var = tk.IntVar(value=200)
        self.b_slider = ttk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL,
                                  variable=self.b_var, command=self.on_slider_change)
        self.b_slider.grid(row=2, column=1, sticky="ew", padx=5, pady=5)
        self.b_label = ttk.Label(control_frame, text="200")
        self.b_label.grid(row=2, column=2, padx=5, pady=5)

        control_frame.columnconfigure(1, weight=1)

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

        log_frame = ttk.LabelFrame(main, text="Log")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = tk.Text(log_frame, height=8, state="disabled")
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def refresh_ports(self):
        ports = serial.tools.list_ports.comports()
        port_display = []
        for p in ports:
            desc = p.description if p.description else "Unknown"
            port_display.append(f"{p.device} - {desc}")
        
        self.port_combo["values"] = port_display
        if port_display and not self.port_var.get():
            self.port_var.set(port_display[0])
        
        self.log(f"Found {len(ports)} port(s)")

    def toggle_connection(self):
        if self.serial_port and self.serial_port.is_open:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        port_display = self.port_var.get()
        if not port_display:
            messagebox.showwarning("No port selected", "Please select a COM port.")
            return
        
        port_name = port_display.split(' - ')[0]

        try:
            self.serial_port = serial.Serial(port_name, baudrate=115200, timeout=0.1)
            self.running = True
            
            self.rx_thread = threading.Thread(target=self._rx_worker, daemon=True)
            self.rx_thread.start()
            
            self.log(f"Connected to {port_name}")
            self.connect_btn.config(text="Disconnect")
            self.status_label.config(text="● Connected", foreground="green")
            
            time.sleep(0.2)
            
        except serial.SerialException as e:
            messagebox.showerror("Connection error", f"Could not open port:\n{e}")
            self.serial_port = None
            self.log(f"Connection failed: {e}")

    def disconnect(self):
        self.running = False
        if self.serial_port:
            port_name = self.serial_port.port
            self.serial_port.close()
            self.serial_port = None
            self.log(f"Disconnected from {port_name}")
        
        if self.rx_thread:
            self.rx_thread.join(timeout=1.0)
            self.rx_thread = None
        
        self.connect_btn.config(text="Connect")
        self.status_label.config(text="● Disconnected", foreground="red")

    def _rx_worker(self):
        while self.running and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting > 0:
                    line = self.serial_port.readline().decode('ascii', errors='ignore').strip()
                    if line:
                        self.root.after(0, lambda l=line: self.log(f"< {l}"))
            except Exception as e:
                self.root.after(0, lambda: self.log(f"RX error: {e}"))
                break
            time.sleep(0.05)

    def send_command(self, cmd: str):
        if not (self.serial_port and self.serial_port.is_open):
            self.log("Not connected")
            messagebox.showwarning("Not connected", "Please connect first.")
            return

        if not cmd.endswith("\n"):
            cmd += "\n"

        try:
            self.serial_port.write(cmd.encode("ascii"))
            self.log(f"> {cmd.strip()}")
        except serial.SerialException as e:
            self.log(f"Error: {e}")
            self.disconnect()

    def on_slider_change(self, _event=None):
        self.x_label.config(text=str(int(self.x_var.get())))
        self.y_label.config(text=str(int(self.y_var.get())))
        self.b_label.config(text=str(int(self.b_var.get())))

    def apply_settings(self):
        x = int(self.x_var.get())
        y = int(self.y_var.get())
        b = int(self.b_var.get())
        pattern = self.pattern_var.get()

        cmd = f"SET X={x};Y={y};B={b};PATTERN={pattern}"
        self.send_command(cmd)

    def start_scan(self):
        self.send_command("START")
        self.log("Scan started")

    def stop_scan(self):
        self.send_command("STOP")
        self.log("Scan stopped")

    def log(self, msg: str):
        self.log_text.config(state="normal")
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"{timestamp} {msg}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = MEMSMetaLensGUI(root)
    root.mainloop()
