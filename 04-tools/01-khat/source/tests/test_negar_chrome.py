import sys, os, pty, fcntl, termios, struct, select, time, subprocess, tempfile
from pathlib import Path
editor=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
 d=Path(d)
 (d/'conf').mkdir()
 target=d/'preserve.md'; target.write_text('safe\n')
 launcher=d/'launcher'; launcher.write_text('#!/bin/sh\nprintf "%s\\n" reached >> "'+str(d/'called')+'"\n'); launcher.chmod(0o700)
 master, slave=pty.openpty()
 fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',24,120,0,0))
 env={**os.environ,'HOME':str(d),'XDG_CONFIG_HOME':str(d),'MICRO_CONFIG_HOME':str(d/'conf'),'TERM':'xterm-256color','KHAT_EDITOR_CHROME':'1','KHAT_MAIN_MENU':str(launcher)}
 def controlling_tty():
  os.setsid(); fcntl.ioctl(0,termios.TIOCSCTTY,0)
 p=subprocess.Popen([editor,'-config-dir',str(d/'conf'),str(target)],stdin=slave,stdout=slave,stderr=slave,env=env,preexec_fn=controlling_tty)
 os.close(slave)
 def read(seconds):
  until=time.monotonic()+seconds; out=b''
  while time.monotonic()<until:
   if not select.select([master],[],[],0.1)[0]:continue
   try: out+=os.read(master,65536)
   except OSError:break
  return out
 try:
  out=read(0.8)
  for needle in (b'Home','◆'.encode(),b'Khat Negar',b'preserve.md',b'Quit',b'Help',b'Save'):
   assert needle in out, (needle,out[:1800])
  for x in (2,7):
   os.write(master, f'\x1b[<0;{x};1M\x1b[<0;{x};1m'.encode())
   read(0.4)
  assert (d/'called').read_text()=='reached\n'*2
  os.write(master,b'\x11')
  read(0.4)
  assert p.wait(timeout=2)==0
  assert target.read_text()=='safe\n'
 finally:
  os.close(master)
  if p.poll() is None: p.kill();p.wait()
print('PASS: breadcrumb, filename, ribbon, Home click, logo click, return to editor, Ctrl+Q, unmodified file')
