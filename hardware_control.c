// hardware_control.c
// Hardware abstraction for MEMS mirror control, LED brightness, and scanning patterns
// STM32G474 + MEMS metalens + LED driver

#include "hardware_control.h"
#include "main.h"
#include <string.h>
#include <math.h>

// === CONFIGURATION - Update these with your actual peripherals ===
// Example: If you're using TIM1 CH1/CH2 for X/Y DAC outputs via PWM
// and TIM3 CH1 for LED PWM brightness

// Uncomment and configure based on your CubeMX setup:
// extern TIM_HandleTypeDef htim1;  // MEMS X/Y control
// extern TIM_HandleTypeDef htim2;  // Scan timing
// extern TIM_HandleTypeDef htim3;  // LED PWM
// extern DAC_HandleTypeDef hdac1;  // If using DAC for MEMS control

// === GLOBAL STATE ===
static uint8_t current_x_amplitude = 128;
static uint8_t current_y_amplitude = 128;
static uint8_t current_brightness = 200;
static char current_pattern[16] = "RASTER";
static volatile uint8_t scan_running = 0;

// Scanning state
static uint16_t scan_step = 0;
static const uint16_t RASTER_STEPS = 256;  // Full raster scan resolution

// === MEMS CONTROL ===

void MEMS_SetXAmplitude(uint8_t x)
{
    current_x_amplitude = x;
    
    // === OPTION 1: Using PWM (e.g., TIM1 CH1) ===
    // Scale 0-255 to timer duty cycle (0-ARR)
    // uint32_t duty = (x * htim1.Init.Period) / 255;
    // __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, duty);
    
    // === OPTION 2: Using DAC (e.g., DAC1 CH1) ===
    // Scale 0-255 to 12-bit DAC (0-4095)
    // uint32_t dac_value = (x * 4095) / 255;
    // HAL_DAC_SetValue(&hdac1, DAC_CHANNEL_1, DAC_ALIGN_12B_R, dac_value);
    
    // === OPTION 3: Using GPIO + external DAC via SPI/I2C ===
    // Implement your custom driver here
    
    // Placeholder for demonstration:
    (void)x;  // Remove this when you add actual hardware code
}

void MEMS_SetYAmplitude(uint8_t y)
{
    current_y_amplitude = y;
    
    // Similar to X amplitude - use TIM1 CH2 or DAC1 CH2
    // uint32_t duty = (y * htim1.Init.Period) / 255;
    // __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, duty);
    
    // OR for DAC:
    // uint32_t dac_value = (y * 4095) / 255;
    // HAL_DAC_SetValue(&hdac1, DAC_CHANNEL_2, DAC_ALIGN_12B_R, dac_value);
    
    (void)y;  // Remove when implemented
}

// === LED CONTROL ===

void LED_SetBrightness(uint8_t brightness)
{
    current_brightness = brightness;
    
    // === Using PWM (e.g., TIM3 CH1) ===
    // uint32_t duty = (brightness * htim3.Init.Period) / 255;
    // __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, duty);
    
    // === Using GPIO for simple on/off ===
    // if (brightness > 128) {
    //     HAL_GPIO_WritePin(LED_GPIO_Port, LED_Pin, GPIO_PIN_SET);
    // } else {
    //     HAL_GPIO_WritePin(LED_GPIO_Port, LED_Pin, GPIO_PIN_RESET);
    // }
    
    (void)brightness;  // Remove when implemented
}

// === SCANNING PATTERNS ===

void Scan_SetPattern(const char *pattern)
{
    strncpy(current_pattern, pattern, sizeof(current_pattern) - 1);
    current_pattern[sizeof(current_pattern) - 1] = '\0';
}

void Scan_Start(void)
{
    scan_running = 1;
    scan_step = 0;
    
    // === Start scan timer (e.g., TIM2 at 1kHz for smooth scanning) ===
    // HAL_TIM_Base_Start_IT(&htim2);
    
    // Example: If using a periodic timer interrupt to update scan position
}

void Scan_Stop(void)
{
    scan_running = 0;
    
    // === Stop scan timer ===
    // HAL_TIM_Base_Stop_IT(&htim2);
    
    // Optionally return MEMS to center position
    // MEMS_SetXAmplitude(128);
    // MEMS_SetYAmplitude(128);
}

uint8_t Scan_IsRunning(void)
{
    return scan_running;
}

// === SCAN UPDATE (call this from timer interrupt) ===

void Scan_UpdateStep(void)
{
    if (!scan_running) return;
    
    uint8_t x_pos = 128, y_pos = 128;  // Default center
    
    if (strcmp(current_pattern, "RASTER") == 0)
    {
        // Simple raster: sweep X, step Y
        uint8_t row = scan_step / 32;      // 8 rows
        uint8_t col = (scan_step % 32) * 8; // 32 columns
        
        x_pos = col;
        y_pos = row * 32;
        
        scan_step++;
        if (scan_step >= RASTER_STEPS) scan_step = 0;
    }
    else if (strcmp(current_pattern, "LISSAJOUS") == 0)
    {
        // Lissajous curve: X = A*sin(a*t), Y = B*sin(b*t)
        float t = (float)scan_step / 100.0f;
        float x_norm = 0.5f + 0.5f * sinf(3.0f * t);  // 3:2 ratio
        float y_norm = 0.5f + 0.5f * sinf(2.0f * t);
        
        x_pos = (uint8_t)(x_norm * 255.0f);
        y_pos = (uint8_t)(y_norm * 255.0f);
        
        scan_step++;
        if (scan_step >= 628) scan_step = 0;  // ~2*pi*100
    }
    else if (strcmp(current_pattern, "STATIC_POINT") == 0)
    {
        // Just hold current positions from sliders
        x_pos = current_x_amplitude;
        y_pos = current_y_amplitude;
    }
    
    // Apply scaled positions
    uint8_t x_scaled = (x_pos * current_x_amplitude) / 255;
    uint8_t y_scaled = (y_pos * current_y_amplitude) / 255;
    
    MEMS_SetXAmplitude(x_scaled);
    MEMS_SetYAmplitude(y_scaled);
}

// === EXAMPLE: Timer interrupt callback ===
// Uncomment and add to stm32g4xx_it.c or your timer callback:
/*
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM2)  // Scan update timer
    {
        Scan_UpdateStep();
    }
}
*/

// === INITIALIZATION ===

void Hardware_Init(void)
{
    // Initialize hardware states
    MEMS_SetXAmplitude(128);  // Center
    MEMS_SetYAmplitude(128);  // Center
    LED_SetBrightness(200);   // Moderate brightness
    
    // === Start PWM channels if needed ===
    // HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1);  // MEMS X
    // HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_2);  // MEMS Y
    // HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);  // LED
    
    // === Start DAC if needed ===
    // HAL_DAC_Start(&hdac1, DAC_CHANNEL_1);
    // HAL_DAC_Start(&hdac1, DAC_CHANNEL_2);
}
