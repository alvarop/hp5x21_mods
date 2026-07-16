# HP5x21 Rerouter/Interface Boards

## Rerouter
This board is inspired by [CuriousMarc's project](https://www.youtube.com/@CuriousMarc) (Shown in [one of his videos](https://youtu.be/GkLLCv1meyU?si=JFWboM7TW5HpjBkx&t=726))

It replaces one of the ICs in the counter that used to route the counter data out the printer/logger port in the back and switches the direction. The digits then are controlled from the rear port instead of the actual frequency count, making this a "generic" 5-6 digit nixie tube display.

![Rerouter boards in place](img/rerouter.jpeg)

## Interface
This board needs a "moded" counter with the rerouter boards in place. It then allows for a Raspberry Pi Pico to control the digits on the counter. It is powered directly by the counter and can be programmed over USB.

![Rerouter boards in place](img/interface.jpeg)

## Documentation
Scans of the original manuals: 
* [HP 5221B and 5321B Electronic Counters Operating and Service Manual](https://archive.org/details/hp-5221-b-and-5321-b-electronic-counters-operating-and-service-manual-prefix-744) 
* [HP 5221A And 5321A Electronic Counters Operating And Service Manual](https://archive.org/details/hp-5221-a-and-5321-a-electronic-counters-operating-and-service-manual-prefix-740)

Project is likely using footprints/symbols/3d models from my own library here: https://github.com/alvarop/kicad6
