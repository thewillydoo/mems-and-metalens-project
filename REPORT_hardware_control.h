// hardware_control.h
// Author: William Luo

#pragma once
#include <stdint.h>

void MEMS_SetXAmplitude(uint8_t x);
void MEMS_SetYAmplitude(uint8_t y);
void LED_SetBrightness(uint8_t brightness);

void Scan_SetPattern(const char *pattern);
void Scan_Start(void);
void Scan_Stop(void);
uint8_t Scan_IsRunning(void);
void Scan_UpdateStep(void);

void Hardware_Init(void);
