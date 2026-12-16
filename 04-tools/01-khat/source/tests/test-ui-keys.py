
import errno,fcntl,os,pty,re,select,struct,subprocess,sys,tempfile,termios,time
from pathlib import Path
C=Path(sys.argv[1] if len(sys.argv)>1 else "./khat").resolve()
sys.path.insert(0,str(C.parent))
import khat_ui as u

PROBE=b"\x1b]11;rgb:0a0a/0a0a/0f0f\x1b\\\x1b[6;38;18t\x1bP>|libghostty\x1b\\\x1b[?2026;2$y\x1b_Gi=4001;OK\x1b\\\x1b_Gi=4002;EINVAL\x1b\\\x1b_Gi=4003;EINVAL\x1b\\\x1b[?62;22c"
class Session:
 def __init__(self,root,args,ghost=False,extras=None):
  self.master,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",30,132,2376,1102))
  def tty_session():
   os.setsid();fcntl.ioctl(slave,termios.TIOCSCTTY,0)
  env=dict(os.environ,HOME=str(root),PATH="/usr/bin:/bin",TERM="xterm-256color",
     TERM_PROGRAM="ghostty" if ghost else "Apple_Terminal",LANG="en_US.UTF-8",
     KHAT_PYTHON=sys.executable)
  # Explicitly point to the existing test copy's two bundled native files.
  env["KHAT_MDD"]=str(C.parent/"bin/khat-nama")
  env["KHAT_RAW"]=str(root/"editor-stub")
  env["KHAT_LOGO"]=str(C.parent/"share/logo.png")
  env.pop("TMUX",None);env.pop("KITTY_WINDOW_ID",None)
  if extras:env.update(extras)
  self.p=subprocess.Popen([str(C),*args],cwd=root,env=env,stdin=slave,stdout=slave,stderr=slave,preexec_fn=tty_session)
  os.close(slave);self.data=b"";self.answers=0;self.ghost=ghost
 def pump(self,secs):
  until=time.monotonic()+secs
  while time.monotonic()<until:
   if not select.select([self.master],[],[],min(.08,max(0,until-time.monotonic())))[0]:continue
   try:x=os.read(self.master,65536)
   except OSError as e:
    if e.errno==errno.EIO:break
    raise
   self.data+=x
   if self.ghost:
    requests=len(re.findall(rb'\x1b_G[^\x1b]*i=4001',self.data))
    if requests>self.answers:
     self.answers=requests
     os.write(self.master,PROBE)
 def expect(self,needle,start=0,timeout=6):
  if isinstance(needle,str):needle=needle.encode()
  until=time.monotonic()+timeout
  while needle not in self.data[start:] and time.monotonic()<until:
   self.pump(.06)
   if self.p.poll() is not None:break
  assert needle in self.data[start:],(needle,self.data[start:][-1000:],self.p.poll())
 def press(self,seq):
  start=len(self.data)
  os.write(self.master,seq)
  return start
 def quit(self,seq):
  self.press(seq)
  until=time.monotonic()+3
  while self.p.poll() is None and time.monotonic()<until:self.pump(.04)
  assert self.p.poll()==0,(seq,self.data[-1000:])
 def close(self):
  if self.p.poll() is None:
   try:self.press(b"\x03");self.pump(.15)
   except OSError:pass
  if self.p.poll() is None:self.p.kill()
  self.p.wait();os.close(self.master)

# Apple UCKeyTranslate hardware mappings, with CSI-u base-layout alternatives,
# Windows-style xterm modifyOtherKeys reports, and legacy shared Ctrl bytes.
codes={
 "abc":{"help":b"\x1b[47;5u","quit":b"\x1b[113;5u","e":b"\x1b[101;5u",
        "menu":b"\x1b[92;5u","picker":b"\x1b[112;5u","toc":b"t","find":b"/","read":b"1","n":b"n"},
 "persian":{"help":b"\x1b[1688::47;5u","quit":b"\x1b[1590::113;5u","e":b"\x1b[1579::101;5u",
        "menu":b"\x1b[92;5u","picker":b"\x1b[1581::112;5u","toc":"ف".encode(),"find":"ژ".encode(),"read":"۱".encode(),"n":"ر".encode()},
}
codes["legacy"]={**codes["abc"],"help":b"\x1f","quit":b"\x11","e":b"\x05","menu":b"\x1c","picker":b"\x10"}
codes["persian_without_base"]={**codes["persian"],"help":b"\x1b[1688;5u","quit":b"\x1b[1590;5u",
    "e":b"\x1b[1579;5u","picker":b"\x1b[1581;5u"}
for actual,expected in [
 (b"\x11",b"\x11"),(b"\x1f",b"\x1f"),(b"\x1b[27;5;1590~",b"\x11"),
 (b"\x1b[1590;5u",b"\x11"),(b"\x1b[1590;197u",b"\x11"),
 (b"\x1b[1688;5u",b"\x1f"),(b"\x1b[47;5u",b"\x1f"),(b"\x1b[27;5;47~",b"\x1f"),
 (b"\x1b[1590::113;5:3u",b""),(b"\x1b[57417u",b"\x1b[D"),(b"\x1b[57418u",b"\x1b[C"),
 (b"\x1bOP",b"\x1f"),(b"\x1b[11~",b"\x1f")
]:
 assert u.normalized_key(actual)==expected,(actual,u.normalized_key(actual),expected)

with tempfile.TemporaryDirectory(prefix="khat-key-audit-") as tmp:
 home=Path(tmp)
 stub=home/"editor-stub"
 stub.write_text('#!/bin/sh\nprintf "KHAT_EDITOR_HARNESS:%s\\n" "$1"\n')
 stub.chmod(0o700)
 abc_md=home/"fixture.md"
 abc_md.write_text("# Fixture\n\nسلام a Qwen 12\n\n## NamedSectionTest\n\n### Another\n")
 nav=home/"browser";nav.mkdir();child=nav/"folder";child.mkdir()
 leaf=child/"sample.txt";leaf.write_text("FILE_CONTENT_ONLY")
 csv=home/"csv.csv";csv.write_text("header,other\nHELLO_CSV,x\n")
 for locale,k in codes.items():
  s=Session(home,[],ghost=True,extras={"KHAT_NO_GRAPHICS":"1"})
  try:
   s.expect("2.0.0")
   s.expect(b"\x1b[>5u")
   st=s.press(k["help"]);s.expect("1 / 2",st)
   st=s.press(k["n"]);s.expect("khat nama README.md",st)
   st=s.press(b"\x1b");s.expect("2.0.0",st)
   st=s.press(b"\x1bOP");s.expect("1 / 2",st)
   st=s.press(b"\x1b");s.expect("2.0.0",st)
   s.quit(k["quit"])
  finally:s.close()
  s=Session(home,["gard",str(nav)],ghost=True)
  try:
   s.expect("folder")
   st=s.press(k["help"]);s.expect("Backspace",st)
   st=s.press(b"\x1b");s.expect("folder",st)
   st=s.press(b"\x1bOC");s.expect("FILE_CONTENT_ONLY",st)
   st=s.press(b"\x1b[1C");s.expect("FILE_CONTENT_ONLY",st)
   st=s.press(k["menu"]);s.expect("2.0.0",st)
   st=s.press(b"\x1b");s.expect("FILE_CONTENT_ONLY",st)
   st=s.press(b"\x1b");s.expect("sample.txt",st)
   st=s.press(b"\x1b[D");s.expect("folder",st)
   s.quit(k["quit"])
  finally:s.close()
  s=Session(home,["nama",str(csv)],ghost=True,extras={"KHAT_NO_GRAPHICS":"1"})
  try:
   s.expect("HELLO_CSV")
   st=s.press(k["help"]);s.expect("Ctrl+E",st)
   st=s.press(b"\x1b");s.expect("HELLO_CSV",st)
   st=s.press(k["e"]);s.expect("KHAT_EDITOR_HARNESS:",st)
   st=s.press(k["quit"])
   until=time.monotonic()+3
   while s.p.poll() is None and time.monotonic()<until:s.pump(.05)
   if s.p.poll() is None:s.quit(b"\x11")
   else:assert s.p.poll()==0
  finally:s.close()
  s=Session(home,["nama",str(abc_md)],ghost=True)
  try:
   s.expect(b"\x1b[2;1H\x1b_Ga=p,")
   s.expect(b"\x1b[>5u")
   st=s.press(k["help"]);s.expect("Ctrl+Q  q",st)
   st=s.press(b"\x1b");s.expect(b"a=p,",st)
   st=s.press(b"\x1b[11~");s.expect("Ctrl+Q  q",st)
   st=s.press(b"\x1b");s.expect(b"a=p,",st)
   st=s.press(k["toc"]);s.expect("NamedSectionTest",st)
   st=s.press(k["picker"]);s.expect("fixture.md",st)
   st=s.press(b"\x1b");s.expect(b"a=p,",st)
   st=s.press(k["menu"]);s.expect("2.0.0",st)
   st=s.press(k["quit"]);s.expect(b"a=p,",st)
   # Search must receive the real literal Persian, not physical shortcut letters.
   st=s.press(k["find"]);s.expect(" /",st)
   st=s.press("سلام".encode()+b"\x1b[1579::101u")
   s.expect("سلامث",st)
   st=s.press(b"\x1b");s.expect(b"a=p,",st)
   st=s.press(k["e"]);s.expect("KHAT_EDITOR_HARNESS:",st)
   # Rich restores terminal after the short-lived harness. Read until it finishes redrawing.
   s.expect(b"a=p,",st)
   s.quit(k["quit"])
  finally:s.close()
  print("PASS",locale,"landing, folder navigation, plain reader, rich: help/menu/quit/search/picker/TOC/edit",flush=True)
 # Physical slash without an encoded modifier is indistinguishable from find.
 # Open-with-system actions stay local/mocked in this test, so no browser launches.
 state=u.UI("open",csv);state.old_size=os.terminal_size((100,25));calls=[]
 state.external_open=lambda path:calls.append(path)
 state.handle("خ".encode());state.handle(b"\x1b[1582::111;5u")
 assert calls==[csv,csv]
print("PASS raw/CSI-u/modifyOtherKeys variants, F1 fallback, and guarded open actions")

