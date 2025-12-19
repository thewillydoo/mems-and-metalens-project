// hardware_control.h
// Hardware abstraction layer for MEMS mirror and LED control
#pragma once

#include <stdint.h>

// === MEMS Mirror Control ===
// Set X-axis deflection amplitude (0-255)
void MEMS_SetXAmplitude(uint8_t x);

// Set Y-axis deflection amplitude (0-255)
void MEMS_SetYAmplitude(uint8_t y);

// === LED Control ===
// Set LED brightness (0-255, where 0=off, 255=max)
void LED_SetBrightness(uint8_t brightness);

// === Scanning Control ===
// Set scan pattern: "RASTER", "STATIC_POINT", "LISSAJOUS"
void Scan_SetPattern(const char *pattern);

// Start scanning with the current pattern
void Scan_Start(void);

// Stop scanning
void Scan_Stop(void);

// Query scan state
uint8_t Scan_IsRunning(void);

// Update scan step (call from timer interrupt)
void Scan_UpdateStep(void);

// === Initialization ===
// Initialize all hardware peripherals
void Hardware_Init(void);
