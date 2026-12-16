import sys, os, pty, select, fcntl, termios, struct, tempfile, time
from pathlib import Path
w=Path(__file__).parent
exe=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    (d/'f.md').write_text('# Tiny document\n\nسلام دنیا\n')
    home=d/'home'; home.write_text('#!/bin/sh\nprintf "HOME_CLICK_FIXTURE\\n"\n'); home.chmod(0o700)
    env=dict(os.environ, HOME=td, XDG_CONFIG_HOME=td, TERM='xterm-256color', TERM_PROGRAM='ghostty',KHAT_VIEWER_CHROME='1', KHAT_MAIN_MENU=str(home))
    pid, fd=pty.fork()
    if pid==0:
        os.chdir(td); os.execve(str(exe), [str(exe), 'f.md'],env)
    try:
        fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',24,120,2400,960))
        response=b'\x1b]11;rgb:0a0a/0a0a/0f0f\x1b\\\x1b[6;40;20t\x1bP>|libghostty\x1b\\\x1b[?2026;2$y\x1b_Gi=4001;OK\x1b\\\x1b_Gi=4002;EINVAL\x1b\\\x1b_Gi=4003;EINVAL\x1b\\\x1b[?62;22c'
        def wait(needle,sec=8):
            b=b''; deadline=time.monotonic()+sec; told=False
            while needle not in b and time.monotonic()<deadline:
                if select.select([fd],[],[],.1)[0]:
                    b+=os.read(fd,65536)
                if not told and b'i=4001' in b:
                    os.write(fd,response); told=True
            assert needle in b, b[-1500:]
            return b
        header=wait(b'Khat Nama')
        assert b'Home ' in header and b'/  ' in header
        for trigger in (b'/', b'\x06'):
            os.write(fd,trigger)
            wait(b' /')
            os.write(fd,'سلام'.encode())
            wait('ﻡﺎﻠﺳ'.encode())
            os.write(fd,b'\r')
            wait(b'1/1')
        os.write(fd,b'\x1b[<0;8;1M')
        wait(b'HOME_CLICK_FIXTURE')
    finally:
        try:os.kill(pid,9)
        except ProcessLookupError:pass
        os.close(fd); os.waitpid(pid,0)
print('Passed: English breadcrumb, Persian prompt, logical match, clicking the logo column.')
