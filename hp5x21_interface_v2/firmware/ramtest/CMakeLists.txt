# RAM-only display test for interface v2 boards without flash (RP2350B fitted).
# cmake -DPICO_SDK_PATH=... -DPICO_TINYUSB_PATH=... ; picotool load -f -x ramtest.elf
cmake_minimum_required(VERSION 3.13)
set(PICO_PLATFORM rp2350-arm-s)
set(PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/../boards/HP5X21_V2)
set(PICO_BOARD hp5x21_v2)
include(${PICO_SDK_PATH}/pico_sdk_init.cmake)
project(ramtest C CXX ASM)
pico_sdk_init()
add_executable(ramtest main.c)
target_link_libraries(ramtest pico_stdlib hardware_adc)
pico_set_binary_type(ramtest no_flash)
pico_enable_stdio_usb(ramtest 1)
pico_enable_stdio_uart(ramtest 0)
