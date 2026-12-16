"""PTY regression for stacked Home, ribbon navigation and logical plain-view find."""

import os
import pty
from pathlib import Path
import re
import select
import signal
import struct
import termios
import fcntl
import errno
import subprocess
import sys
import tempfile
import time
import unittest

SOURCE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SOURCE))
os.environ['KHAT_NATIVE_BIDI']='0'
from khat_ui import visual

class Session:
 def __init__(self,home,*argv,rows=30,cols=120):
  self.master,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",rows,cols,0,0))
  def tty_session():
   os.setsid();fcntl.ioctl(slave,termios.TIOCSCTTY,0)
  env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'cfg'),
           TERM="xterm-256color",TERM_PROGRAM="ghostty",KHAT_NO_GRAPHICS="1",
           KHAT_NATIVE_BIDI="0",KHAT_PYTHON=sys.executable)
  self.p=subprocess.Popen([str(SOURCE/'khat'),*map(str,argv)],cwd=home,env=env,
                         stdin=slave,stdout=slave,stderr=slave,preexec_fn=tty_session)
  os.close(slave)
 def press(self,data):
  os.write(self.master,data)
 def until(self,needle):
  if isinstance(needle,str):needle=needle.encode()
  data=b'';end=time.monotonic()+4
  while needle not in data and time.monotonic()<end:
   if not select.select([self.master],[],[],.15)[0]:continue
   try:data+=os.read(self.master,65536)
   except OSError as err:
    if err.errno==errno.EIO:break
    raise
  assert needle in data,(needle,data[-1000:])
  return data
 def close(self):
  if self.p.poll() is None:
   try:os.write(self.master,b"\x03")
   except OSError:pass
  end=time.monotonic()+2
  while self.p.poll() is None and time.monotonic()<end:
   if not select.select([self.master],[],[],.08)[0]:continue
   try:os.read(self.master,65536)
   except OSError:break
  if self.p.poll() is None:self.p.kill()
  self.p.wait(timeout=3);os.close(self.master)

class ChromeTests(unittest.TestCase):
 def setUp(self):
  temp=tempfile.TemporaryDirectory()
  self.addCleanup(temp.cleanup);self.home=Path(temp.name)
  (self.home/'start.md').write_text('# Start')
  (self.home/'folder').mkdir()
 def start(self,*argv,**size):
  s=Session(self.home,*argv,**size);self.addCleanup(s.close);return s
 def test_home_and_gard(self):
  s=self.start()
  data=s.until('Open')
  self.assertIn(b'Khat Home',data)
  labels=[visual(l).encode() for l in ('۱  خط گرد','۲  خط نگار')]
  position=lambda label: re.findall(rb'\x1b\[(\d+);(\d+)H[^H]*$',data[:data.index(label)])[-1]
  one,two=map(position,labels)
  self.assertEqual(one[1],two[1]);self.assertLess(int(one[0]),int(two[0]))
  s.press(b'\r')
  data=s.until('Preview')
  self.assertIn(b'Files',data)
  self.assertIn(b'Khat Gard',data)
  self.assertIn(b'Home',data)
  for x in (2,7): # Home text and brand mark share a click target
   s.press(f'\x1b[<0;{x};1M'.encode())
   s.until('Khat Home')
   s.press(b'\x1b')
   s.until('Khat Gard')
 def test_fallback_find_routes_preserve_persian(self):
  doc=self.home/'notes.txt'
  doc.write_text('\n'.join(['line']*45+['سلامث world','after']))
  s=self.start('nama',doc,rows=18,cols=87)
  s.until('Khat Nama')
  for key in (b'/',b'\x06'):
   s.press(key);s.until('Find:')
   s.press('سلام'.encode()+b'\x1b[1579::101u')
   frame=s.until(visual('سلامث world'))
   self.assertIn(visual('سلامث').encode(),frame)
   s.press(b'\x1b');s.until('Khat Nama')

if __name__=='__main__':unittest.main()
