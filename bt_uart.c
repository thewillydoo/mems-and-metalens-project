// bt_uart.c
#include "bt_uart.h"
#include "hardware_control.h"
#include "main.h"
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <ctype.h>

// Extern from CubeMX
extern UART_HandleTypeDef huart2;

// === RX line buffer ===
#define BT_RX_BUF_SIZE 128

static uint8_t  rx_byte;
static char     rx_line_buf[BT_RX_BUF_SIZE];
static uint16_t rx_line_pos = 0;

// Forward decls
static void BT_ProcessLine(char *line);
static void BT_HandleSet(char *params);
static void BT_HandleStart(void);
static void BT_HandleStop(void);

// === Public API ===

void BT_Init(void)
{
    // Start first interrupt-based receive
    HAL_UART_Receive_IT(&huart2, &rx_byte, 1);
}

void BT_SendString(const char *s)
{
    HAL_UART_Transmit(&huart2, (uint8_t *)s, (uint16_t)strlen(s), HAL_MAX_DELAY);
}

// Called from usart ISR callback
void BT_UART_RxCallback(void)
{
    if (rx_byte == '\n' || rx_byte == '\r')
    {
        if (rx_line_pos > 0)
        {
            rx_line_buf[rx_line_pos] = '\0';
            BT_ProcessLine(rx_line_buf);
            rx_line_pos = 0;
        }
    }
    else
    {
        if (rx_line_pos < BT_RX_BUF_SIZE - 1)
        {
            rx_line_buf[rx_line_pos++] = (char)rx_byte;
        }
        // else: overflow, drop chars (simple but fine for project)
    }

    // Re-arm interrupt
    HAL_UART_Receive_IT(&huart2, &rx_byte, 1);
}

// === Command processing ===

static void BT_ProcessLine(char *line)
{
    // Trim leading spaces
    while (isspace((unsigned char)*line)) line++;

    if (strncmp(line, "SET", 3) == 0)
    {
        char *params = line + 3;
        BT_HandleSet(params);
    }
    else if (strncmp(line, "START", 5) == 0)
    {
        BT_HandleStart();
    }
    else if (strncmp(line, "STOP", 4) == 0)
    {
        BT_HandleStop();
    }
    else
    {
        BT_SendString("ERR:UNKNOWN_CMD\r\n");
    }
}

static int clamp_int(int v, int min_v, int max_v)
{
    if (v < min_v) return min_v;
    if (v > max_v) return max_v;
    return v;
}

static void BT_HandleSet(char *params)
{
    int x = 0, y = 0, b = 0;
    char pattern[16] = {0};

    char *x_ptr = strstr(params, "X=");
    char *y_ptr = strstr(params, "Y=");
    char *b_ptr = strstr(params, "B=");
    char *p_ptr = strstr(params, "PATTERN=");

    if (x_ptr) sscanf(x_ptr, "X=%d", &x);
    if (y_ptr) sscanf(y_ptr, "Y=%d", &y);
    if (b_ptr) sscanf(b_ptr, "B=%d", &b);
    if (p_ptr) sscanf(p_ptr, "PATTERN=%15s", pattern);

    x = clamp_int(x, 0, 255);
    y = clamp_int(y, 0, 255);
    b = clamp_int(b, 0, 255);

    // === TODO: hook into drivers ===
    MEMS_SetXAmplitude(x);
    MEMS_SetYAmplitude(y);
    LED_SetBrightness(b);
    Scan_SetPattern(pattern);   // e.g. "RASTER", "STATIC_POINT", "LISSAJOUS"

    BT_SendString("OK:SET\r\n");
}

static void BT_HandleStart(void)
{
    Scan_Start();
    BT_SendString("OK:START\r\n");
}

static void BT_HandleStop(void)
{
    Scan_Stop();
    BT_SendString("OK:STOP\r\n");
}
