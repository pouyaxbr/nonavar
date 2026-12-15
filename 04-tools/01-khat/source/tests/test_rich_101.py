import os, pty, select, tempfile, struct, termios, fcntl, sys, re, time
from pathlib import Path
p=Path(sys.argv[1]).absolute()
class Child:
 def __init__(self,tmp,*args,**extra):
  conf=tmp/"conf";conf.mkdir()
  self.rich_replies=0
  self.rich_bytes=b""
  self.pid,self.m=pty.fork()
  if not self.pid:
   os.chdir(tmp)
   env=dict(os.environ,TERM="xterm-256color",TERM_PROGRAM="ghostty",MICRO_RTL_CONFIG_HOME=str(conf),**extra)
   os.execve(str(p),[str(p),*args],env)
  fcntl.ioctl(self.m,termios.TIOCSWINSZ,struct.pack("HHHH",26,150,0,0))
 def read(self,t=.3):
  b=b"";end=time.monotonic()+t
  while time.monotonic()<end:
   if not select.select([self.m],[],[],max(0,end-time.monotonic()))[0]: break
   try:x=os.read(self.m,65536)
   except OSError:break
   if not x:break
   b+=x
   self.rich_bytes+=x
   matches=len(re.findall(rb'\x1b_G[^\x1b]*i=4001',self.rich_bytes))
   if matches>self.rich_replies:
    self.rich_replies=matches
    os.write(self.m,b"\x1b]11;rgb:0a0a/0a0a/0f0f\x1b\\\x1b[6;38;18t\x1bP>|libghostty\x1b\\\x1b[?2026;2$y\x1b_Gi=4001;OK\x1b\\\x1b_Gi=4002;EINVAL\x1b\\\x1b_Gi=4003;EINVAL\x1b\\\x1b[?62;22c")
  return b
 def write(self,b):os.write(self.m,b)
 def done(self):
  try:os.kill(self.pid,9)
  except ProcessLookupError:pass
  os.waitpid(self.pid,0);os.close(self.m)
def end_col(raw):
 pos=re.findall(rb"\x1b\[2;(\d+)[Hf]",raw)
 assert pos, raw[-1000:]
 return int(pos[-1])
def col(raw):
 m=re.findall(rb"\x1b\[2;(\d+)[Hf]",raw)
 assert m, raw[-500:]
 return int(m[-1])
with tempfile.TemporaryDirectory() as td:
 d=Path(td); c=Child(d,"negar")
 try:
  start=c.read(.9)
  assert b"ft:markdown" in start and b"\x1b[6 q" in start and b"\x1b[>5u" in start, start[-1000:]
  assert not any(y.is_file() for y in d.iterdir())
  line="سلام hello دنیا"
  c.write(line.encode());x=c.read(.6)
  # Leftmost (end) of the RTL paragraph, then right a visible word.
  c.write(b"\x1b[1;3C"); r=c.read(.5)
  c.write(b"\x1b[57350;3u"); l=c.read(.5)
  print("mixed Option moves", col(x),col(r),col(l))
  assert col(r)-col(x)>1 and col(l)<col(r)
  c.write(b"\x1b[1587;5u"); save=c.read(.4)
  assert b"Filename:" in save or b"filename" in save.lower(),save[-500:]
  c.write(b'new.md\r'); c.read(.75)
  assert (d/"new.md").read_bytes().startswith(line.encode())
  c.write(b"\x1b[1670::93;5u"); preview=c.read(1.0)
  assert b'\x1b[2;1H\x1b_Ga=p,' in preview,preview[-800:]
  print("rich_Graphics", b"\x1b_G" in preview)
  # ASCII key always supported; rich reader also has independent Persian mapping.
  c.write("ث".encode()); resume=c.read(2)
  assert b"Ctrl+S" in resume and b"Save" in resume,resume[-1000:]
 finally:c.done()
with tempfile.TemporaryDirectory() as td:
 d=Path(td); c=Child(d,"negar")
 try:
  c.read(.8)
  c.write(b"one two three"); x=c.read(.5)
  c.write(b"\x1b[1;3D"); l=c.read(.5)
  c.write(b"\x1b[1;3C"); r=c.read(.5)
  print("LTR Option moves", col(x),col(l),col(r))
  assert col(x)-col(l)==5 and col(r)==col(x)
 finally:c.done()
print("PASS: steady bar, regular input protected, mixed and LTR physical Option arrows, Ctrl-Persian Save/Preview, fresh Save As + e returns")
