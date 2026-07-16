# Improvement Ideas

* Switch to [RP2354](https://jlcpcb.com/partdetail/RaspberryPi-RP2354B/C39843328)(A or B) since it has built-in flash
* Follow the great [Hardware design with RP2350](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-1-hardware-design-with-rp2350.pdf) document from Raspberry Pi. They have an example minimal kicad project here: https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip (Prefer using native kicad symbols, when available)
* Use parts available on https://jlcpcb.com/parts for easy assembly
* Can use https://github.com/uPesy/easyeda2kicad.py to auto-generate starter symbols/footprints from LCSC/JLC data
* Optional - Use the [RM2 wifi/ble module](https://www.raspberrypi.com/documentation/microcontrollers/radio-modules.html#features)
* Use an external I2C RTC to be able to keep time properly (maybe with backup batter and/or supercap)
* Add a few buttons to set time without having to set over USB/WiFi
* Other option is to just use the Raspberry Pi Pico 2W, but it might not have enough GPIOs for buttons/I2C _and_ all of the counter IO. In that case, we can use shift registers to drive the IO's instead of directly from the RP2350