
import errno,fcntl,os,pty,re,select,struct,subprocess,tempfile,termios,time
from pathlib import Path
import sys
exe=Path(sys.argv[1]).resolve()
assert exe.is_file()
PROBE=b"\x1b]11;rgb:0a0a/0a0a/0f0f\x1b\\\x1b[6;38;18t\x1bP>|libghostty\x1b\\\x1b[?2026;2$y\x1b_Gi=4001;OK\x1b\\\x1b_Gi=4002;EINVAL\x1b\\\x1b_Gi=4003;EINVAL\x1b\\\x1b[?62;22c"
class Session:
 def __init__(self,home,args,cols=100,rows=26,ghost=False):
  self.master,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",rows,cols,2376,1102))
  def tty_session():
   os.setsid();fcntl.ioctl(slave,termios.TIOCSCTTY,0)
  env=dict(HOME=str(home),PATH="/usr/bin:/bin",TERM="xterm-256color",
   TERM_PROGRAM="ghostty" if ghost else "Apple_Terminal",LANG="en_US.UTF-8")
  self.proc=subprocess.Popen([str(exe),*args],cwd=home,env=env,stdin=slave,stdout=slave,stderr=slave,preexec_fn=tty_session)
  os.close(slave);self.frame=b"";self.answers=0;self.ghost=ghost
 def test(self,s=3):
  until=time.monotonic()+s
  while time.monotonic()<until:
   if not select.select([self.master],[],[],.06)[0]:continue
   try:x=os.read(self.master,65536)
   except OSError as err:
    if err.errno==errno.EIO:break
    raise
   self.frame+=x
   if self.ghost:
    match=len(re.findall(rb'\x1b_G[^\x1b]*i=4001',self.frame))
    if match>self.answers:os.write(self.master,PROBE);self.answers=match
 def expect(self,string,start=0,timeout=5):
  text=string.encode() if isinstance(string,str) else string
  until=time.monotonic()+timeout
  while time.monotonic()<until:
   if text in self.frame[start:]:return
   self.test(.1)
  raise AssertionError((text,self.frame[start:][-1000:]))
 def key(self,data):
  os.write(self.master,data)
 def close(self):
  if self.proc.poll() is None:
   try:self.key(b"\x11");self.test(.3)
   except OSError:pass
  if self.proc.poll() is None:self.proc.kill()
  self.proc.wait();os.close(self.master)

with tempfile.TemporaryDirectory(prefix="khat-clean-home-") as root:
 home=Path(root)
 assert not any(home.iterdir())
 # Exact extracted binary is independently runnable, even before installing a launcher.
 out=subprocess.check_output([exe,"--version"],env={"HOME":str(home),"PATH":"/usr/bin:/bin"},text=True)
 assert out.strip()=="KHAT 2.0.0"
 for (cols,rows,ghost) in [(100,26,False),(44,16,False),(36,12,False),(132,30,True)]:
  s=Session(home,[],cols,rows,ghost)
  try:
   s.expect("Khat Home")
   if rows >= 16:
    s.expect("2.0.0")
   if not ghost and rows >= 16:
    frame=s.frame
    author="توسعه داده شده توسط پویا بهرامی".encode()
    assert author in frame and "نسخه: 2.0.0".encode() in frame
    pos=lambda needle: int(re.findall(rb'\x1b\[(\d+);\d+H',frame[:frame.index(needle)])[-1])
    assert pos(author)+1==pos(b"2.0.0")<rows-1
    assert b";166;173;200m" in frame[:frame.index(b"2.0.0")][-80:] or b";92;95;119m" in frame[:frame.index(b"2.0.0")][-80:]
   elif ghost:
    s.expect(b"i=8726101,")
  finally:s.close()
 assert not any(home.iterdir())
 p=home/"test file.md"
 s=Session(home,["negar"],ghost=True)
 try:
  s.expect("Ctrl+S")
  s.key("# Clean package\n\nسلام English".encode())
  start=len(s.frame);s.key(b"\x13")
  s.expect("Filename:",start)
  s.key((p.name+"\r").encode())
  s.expect(p.name,start)
  assert p.read_text().startswith("# Clean package")
  start=len(s.frame);s.key(b"\x1d")
  s.expect(b"\x1b[2;1H\x1b_Ga=p,",start,8)
  s.expect(b"i=8726103,p=1",start,8)
  start=len(s.frame);s.key("ث".encode())
  s.expect("Ctrl+S",start)
  assert (home/".config"/"khat"/"editor").is_dir()
  assert not (home/".config"/"micro").exists() and not (home/".config"/"micro-rtl").exists()
 finally:s.close()
 svg=home/"shape.svg";svg.write_text("<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20'><rect width='20' height='20' fill='red'/></svg>")
 s=Session(home,["nama",svg.name],ghost=True)
 try:
  s.expect(b"i=8726102,c=")
  start=len(s.frame);s.key("ث".encode());s.expect("Ctrl+S",start)
 finally:s.close()
 print("PASS blank HOME: --version, 4 landing sizes incl bundled logo, editor settings scope, fresh rich Markdown preview/return, editable SVG")

