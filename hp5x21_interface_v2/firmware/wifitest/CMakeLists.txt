# RAM-only radio test (RM2 on GPIO28-31) for interface v2 boards without flash.
# cmake -DPICO_SDK_PATH=... ; picotool load -f -x wifitest.elf
cmake_minimum_required(VERSION 3.13)
set(PICO_PLATFORM rp2350-arm-s)
set(PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/../boards/HP5X21_V2)
set(PICO_BOARD hp5x21_v2)
set(PICO_CYW43_SUPPORTED 1)
include(${PICO_SDK_PATH}/pico_sdk_init.cmake)
project(wifitest C CXX ASM)
pico_sdk_init()
add_executable(wifitest main.c)
target_compile_definitions(wifitest PRIVATE
  CYW43_DEFAULT_PIN_WL_REG_ON=28 CYW43_DEFAULT_PIN_WL_CS=29 CYW43_DEFAULT_PIN_WL_DATA_OUT=30 CYW43_DEFAULT_PIN_WL_DATA_IN=30
  CYW43_DEFAULT_PIN_WL_HOST_WAKE=30 CYW43_DEFAULT_PIN_WL_CLOCK=31 CYW43_WL_GPIO_COUNT=3 CYW43_LWIP=0)
target_link_libraries(wifitest pico_stdlib pico_cyw43_arch_none)
pico_set_binary_type(wifitest no_flash)
pico_enable_stdio_usb(wifitest 1)
pico_enable_stdio_uart(wifitest 0)
