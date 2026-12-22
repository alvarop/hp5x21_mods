#ifndef _BOARDS_HP5X21_V2_H
#define _BOARDS_HP5X21_V2_H

#ifndef PICO_RP2350A
#define PICO_RP2350A 0
#endif

#ifndef PICO_DEFAULT_LED_PIN
#define PICO_DEFAULT_LED_PIN 1
#endif

// Default buses go on unconnected pins, away from the shifters.
#define PICO_DEFAULT_I2C 0
#define PICO_DEFAULT_I2C_SDA_PIN 32
#define PICO_DEFAULT_I2C_SCL_PIN 33
#define PICO_DEFAULT_SPI 0
#define PICO_DEFAULT_SPI_RX_PIN 32
#define PICO_DEFAULT_SPI_CSN_PIN 33
#define PICO_DEFAULT_SPI_SCK_PIN 34
#define PICO_DEFAULT_SPI_TX_PIN 35

#define PICO_BOOT_STAGE2_CHOOSE_W25Q080 1
#ifndef PICO_FLASH_SPI_CLKDIV
#define PICO_FLASH_SPI_CLKDIV 2
#endif

#endif
