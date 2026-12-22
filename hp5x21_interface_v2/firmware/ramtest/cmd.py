import os,sys,termios,tty,fcntl,struct,time,select,glob
p=[x for x in glob.glob('/dev/serial/by-id/*Raspberry_Pi*')][0]
f=os.open(p,os.O_RDWR|os.O_NOCTTY); tty.setraw(f)
fcntl.ioctl(f,termios.TIOCMBIS,struct.pack('I',termios.TIOCM_DTR)); time.sleep(.3)
for c in sys.argv[1:]:
    os.write(f,c.encode()+b'\n'); end=time.time()+.5; b=b''
    while time.time()<end:
        if select.select([f],[],[],.1)[0]: b+=os.read(f,512)
    print(f'> {c}\n{b.decode()}',end='')
