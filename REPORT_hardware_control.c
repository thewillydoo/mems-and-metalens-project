// hardware_control.c
// Author: William Luo
// STM32G474 MEMS Metalens Project
#include "hardware_control.h"
#include "main.h"
#include <string.h>
#include <math.h>

extern TIM_HasTypeDef htim1;
extern TIM_HandleTypeDef htim2;
extern TIM_HandleTypeDef htim3;

static uint8_t current_x_amplitude = 128;
static uint8_t current_y_amplitude = 128;
static uint8_t current_brightness = 200;
static char current_pattern[16] = "RASTER";
static volatile uint8_t scan_running = 0;

static uint16_t scan_step = 0;
static const uint16_t RASTER_STEPS = 256;

void MEMS_SetXAmplitude(uint8_t x)
{
    current_x_amplitude = x;
    uint32_t duty = (x * htim1.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, duty);
}

void MEMS_SetYAmplitude(uint8_t y)
{
    current_y_amplitude = y;
    uint32_t duty = (y * htim1.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, duty);
}

void LED_SetBrightness(uint8_t brightness)
{
    current_brightness = brightness;
    uint32_t duty = (brightness * htim3.Init.Period) / 255;
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, duty);
}

void Scan_SetPattern(const char *pattern)
{
    strncpy(current_pattern, pattern, sizeof(current_pattern) - 1);
    current_pattern[sizeof(current_pattern) - 1] = '\0';
}

void Scan_Start(void)
{
    scan_running = 1;
    scan_step = 0;
    HAL_TIM_Base_Start_IT(&htim2);
}

void Scan_Stop(void)
{
    scan_running = 0;
    HAL_TIM_Base_Stop_IT(&htim2);
}

uint8_t Scan_IsRunning(void)
{
    return scan_running;
}

void Scan_UpdateStep(void)
{
    if (!scan_running) return;
    
    uint8_t x_pos = 128, y_pos = 128;
    
    if (strcmp(current_pattern, "RASTER") == 0)
    {
        uint8_t row = scan_step / 32;
        uint8_t col = (scan_step % 32) * 8;
        
        x_pos = col;
        y_pos = row * 32;
        
        scan_step++;
        if (scan_step >= RASTER_STEPS) scan_step = 0;
    }
    else if (strcmp(current_pattern, "LISSAJOUS") == 0)
    {
        float t = (float)scan_step / 100.0f;
        float x_norm = 0.5f + 0.5f * sinf(3.0f * t);
        float y_norm = 0.5f + 0.5f * sinf(2.0f * t);
        
        x_pos = (uint8_t)(x_norm * 255.0f);
        y_pos = (uint8_t)(y_norm * 255.0f);
        
        scan_step++;
        if (scan_step >= 628) scan_step = 0;
    }
    else if (strcmp(current_pattern, "STATIC_POINT") == 0)
    {
        x_pos = current_x_amplitude;
        y_pos = current_y_amplitude;
    }
    
    uint8_t x_scaled = (x_pos * current_x_amplitude) / 255;
    uint8_t y_scaled = (y_pos * current_y_amplitude) / 255;
    
    MEMS_SetXAmplitude(x_scaled);
    MEMS_SetYAmplitude(y_scaled);
}

void Hardware_Init(void)
{
    MEMS_SetXAmplitude(128);
    MEMS_SetYAmplitude(128);
    LED_SetBrightness(200);
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1);
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_2);
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
}
