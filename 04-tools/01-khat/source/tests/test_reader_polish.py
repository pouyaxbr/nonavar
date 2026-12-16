"""Regression through the isolated two-file demo in a controlling PTY."""
import errno, fcntl, os, pty, re, select, struct, subprocess, termios, time, unittest
from pathlib import Path

class ReaderPolishTest(unittest.TestCase):
 def test_changes_details_and_keys(self):
  root=Path(os.environ["D"])
  exe=str(root/"khat-preview")
  env=dict(os.environ,TERM="xterm-256color",TERM_PROGRAM="ghostty",KHAT_NO_GRAPHICS="1")
  fd,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",30,140,0,0))
  def controlling_tty():
   os.setsid();fcntl.ioctl(slave,termios.TIOCSCTTY,0)
  process=subprocess.Popen([exe,"--demo-multi"],env=env,stdin=slave,stdout=slave,stderr=slave,
                           preexec_fn=controlling_tty)
  os.close(slave)
  self.addCleanup(os.close,fd)
  def cleanup():
   if process.poll() is None:
    process.kill()
    try:process.wait(timeout=3)
    except subprocess.TimeoutExpired:pass
  self.addCleanup(cleanup)
  def frame(key=None):
   if key is not None:os.write(fd,key)
   data=b''; deadline=time.monotonic()+7
   while time.monotonic()<deadline:
    if not select.select([fd],[],[],.13)[0]:
     if b'Scroll' in data or b'Hide details' in data:break
     continue
    try:data+=os.read(fd,65536)
    except OSError as err:
     if err.errno==errno.EIO:break
     raise
   return data
  ansi=rb'(?:\x1b\[[0-?]*[ -/]*[@-~])*'
  def ribbon_file(data,name):
   return bool(re.search(rb'\x1b\[2;3H'+ansi+re.escape(name),data))
  a=frame()
  self.assertIn(b'git --no-pager diff --cached --no-ext-diff --no-color --',a)
  self.assertTrue(ribbon_file(a,b'docs/notes.md'))
  self.assertIn('── docs/notes.md'.encode(),a)
  self.assertIn('── src/view.py'.encode(),a)
  self.assertNotIn(b'n / N',a)
  b=frame('و'.encode())
  self.assertIn('╭─ Git details'.encode(),b)
  self.assertIn(b'index ',b);self.assertIn(b'Modified',b)
  self.assertLess(b.index('╭─ Git details'.encode()),b.index(b'Old'))
  scrolled=frame(b'\x1b[F')
  self.assertTrue(ribbon_file(scrolled,b'src/view.py'))
  self.assertIn(b'100%',scrolled)
  for rendered in (a,b,scrolled):
   final=rendered.rsplit(b'\x1b[?2026h',1)[-1]
   self.assertEqual(final.count('›'.encode()),1)
  frame(b'\x1b[H')
  self.assertIn('╰'.encode(),b)
  c=frame(b'\x1b[1662::109u')
  self.assertNotIn('╭─ Git details'.encode(),c)
  self.assertTrue(ribbon_file(c,b'docs/notes.md'))
  self.assertIn(b'0%',c)
  self.assertIn('╭─ Git details'.encode(),frame(b'\x1b[57365u'))
  frame(b'\x1bOQ')
  for forward,back in ((b'n',b'N'),(b'\x1b[1585::110u',b'\x1b[1585:1571:110;2u')):
   self.assertTrue(ribbon_file(frame(forward),b'src/view.py'))
   self.assertTrue(ribbon_file(frame(back),b'docs/notes.md'))
  self.assertIn('╭─ Git details'.encode(),frame(b'm'))
  self.assertNotIn('╭─ Git details'.encode(),frame(b'\x1b'))
  os.write(fd,b'\x1b[1590::113;5u')
  end=time.monotonic()+4;tail=b''
  while time.monotonic()<end and b'\x1b[?1049l' not in tail:
   if not select.select([fd],[],[],.13)[0]:continue
   try:tail+=os.read(fd,65536)
   except OSError as err:
    if err.errno==errno.EIO:break
    raise
  self.assertIn(b'\x1b[?1049l',tail)

if __name__=="__main__":unittest.main()
