#!/usr/bin/env python3
"""Show the current local time (24 h) on the display: sets the board's clock on a second boundary, then switches the card on.
WARNING: switches on the A4 card's 5 V, and with it the 170 V supply."""
import os, tty, time, glob, fcntl, termios, struct, select
f = os.open(glob.glob('/dev/serial/by-id/*Raspberry_Pi*')[0], os.O_RDWR | os.O_NOCTTY); tty.setraw(f)
fcntl.ioctl(f, termios.TIOCMBIS, struct.pack('I', termios.TIOCM_DTR)); time.sleep(.3)
def cmd(c):
    os.write(f, c.encode() + b'\n'); end = time.time() + .5; b = b''
    while time.time() < end:
        if select.select([f], [], [], .1)[0]: b += os.read(f, 512)
    print('>', c, '\n' + b.decode(), end='')
t = int(time.time()) + 1; time.sleep(t - time.time())
cmd('clock ' + time.strftime('%H%M%S', time.localtime(t)))
cmd('on'); cmd('status')
