import os,sys,termios,tty,fcntl,struct,time,select,glob
f=os.open(glob.glob('/dev/serial/by-id/*Raspberry_Pi*')[0],os.O_RDWR|os.O_NOCTTY); tty.setraw(f)
fcntl.ioctl(f,termios.TIOCMBIS,struct.pack('I',termios.TIOCM_DTR)); time.sleep(.3)
for c in sys.argv[1:]:   # wait for the ok/ERR line, up to 18 s
    os.write(f,c.encode()+b'\n'); end=time.time()+18; b=b''
    while time.time()<end and not any(l.startswith(('ok','ERR')) for l in b.decode(errors='replace').split('\n')[:-1]):
        if select.select([f],[],[],.1)[0]: b+=os.read(f,512)
    print(f'> {c}\n{b.decode(errors="replace")}',end='')
