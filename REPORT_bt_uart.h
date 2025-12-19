// bt_uart.h - Bluetooth Command Interface
// Author: William Luo

#pragma once
#include "stm32g4xx_hal.h"

void BT_Init(void);
void BT_SendString(const char *s);
void BT_UART_RxCallback(void);
