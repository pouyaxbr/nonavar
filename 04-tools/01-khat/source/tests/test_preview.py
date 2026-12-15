
import fcntl, os, pty, select, struct, subprocess, termios, time, tempfile, zlib
from pathlib import Path
import khat_ui as u

K=str(Path("khat").resolve())
def png():
 def c(name,data):
  body=name+data
  return struct.pack('>I',len(data))+body+struct.pack('>I',zlib.crc32(body))
 return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+c(b'IDAT',zlib.compress((b'\x00'+b'\xff\x80\x00'*16)*16))+c(b'IEND',b'')
def pdf():
 out=b'%PDF-1.4\n'
 records=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R /Resources << >> >>',b'<< /Length 21 >>\nstream\n10 10 100 100 re f\n\nendstream']
 offsets=[0]
 for i,item in enumerate(records,1):
  offsets.append(len(out));out+=f'{i} 0 obj\n'.encode()+item+b'\nendobj\n'
 end=len(out);out+=b'xref\n0 5\n0000000000 65535 f \n'
 for off in offsets[1:]:out+=f'{off:010d} 00000 n \n'.encode()
 return out+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{end}\n%%EOF\n'.encode()

class Session:
 def __init__(self,args,p,ghost=False,extras=None):
  self.master,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",26,100,0,0))
  env={**os.environ,"TERM":"xterm-256color","TERM_PROGRAM":"ghostty" if ghost else "Apple_Terminal","KHAT_PYTHON":os.sys.executable,"PYTHONDONTWRITEBYTECODE":"1"}
  for remov in ("TMUX","KITTY_WINDOW_ID","KHAT_NO_GRAPHICS","KHAT_UI_FILE","KHAT_UI_STAGE_SELF"):env.pop(remov,None)
  if extras:env.update(extras)
  self.p=subprocess.Popen([K,*args],cwd=p,env=env,stdin=slave,stdout=slave,stderr=slave)
  os.close(slave);self.frame=b''
 def wait(self,wanted,timeout=4):
  if isinstance(wanted,str):wanted=wanted.encode()
  until=time.monotonic()+timeout
  while wanted not in self.frame and time.monotonic()<until:
   if not select.select([self.master],[],[],.06)[0]:continue
   try:self.frame+=os.read(self.master,65536)
   except OSError:break
  assert wanted in self.frame,(wanted,self.frame[-600:].decode(errors='replace'),self.p.poll())
  result=self.frame;self.frame=b''
  return result
 def key(self,k):os.write(self.master,k)
 def close(self):
  end=time.monotonic()+1.5
  if self.p.poll() is None:
   try:self.key(b'q')
   except OSError:pass
  while self.p.poll() is None and time.monotonic()<end:
   if select.select([self.master],[],[],.04)[0]:
    try:os.read(self.master,65536)
    except OSError:break
  if self.p.poll() is None:self.p.kill()
  self.p.wait()
  os.close(self.master)

with tempfile.TemporaryDirectory(prefix="khat-next-tests-") as work:
 p=Path(work);d=p/"nested";d.mkdir();(d/"branch").mkdir();(d/"branch"/"DO_NOT_RECURSE").touch();(d/"INSIDE_ONLY.md").write_text("# A")
 s=Session([],p)
 try:
  s.wait('KHAT');s.key(b'?');s.key(b'n');s.wait('khat nama README.md');s.key(b'g');o=s.wait('INSIDE_ONLY.md');assert b'DO_NOT_RECURSE' not in o
  print("PASS PTY landing -> Nama guide -> Gard folder preview")
 finally:s.close()
 live=p/"doc.md";live.write_text("# BEFORE_MARKER\nیک خط فارسی با Git 12\n")
 s=Session(['nama',live.name],p)
 try:
  o=s.wait('BEFORE_MARKER');assert "یک خط فارسی با Git 12".encode() in o
  replacement=p/"rename-over";replacement.write_text("# AFTER_SAFE_SAVE\n");replacement.replace(live);s.wait('AFTER_SAFE_SAVE')
  print("PASS PTY plain Markdown and external atomic-save refresh, mixed Persian/English output")
 finally:s.close()
 txt=p/"notes.txt";txt.write_text("BEFORE_TEXT")
 s=Session(['nama',txt.name],p)
 try:
  s.wait('BEFORE_TEXT');time.sleep(.45);txt.write_text("AFTER_TEXT");s.wait('AFTER_TEXT')
  print("PASS PTY live plain text")
 finally:s.close()
 imgs=p/"images";imgs.mkdir()
 pic=imgs/"sample.png";pic.write_bytes(png())
 paper=imgs/"sample.pdf";paper.write_bytes(pdf())
 s=Session(['nama',str(pic)],p,True)
 try:s.wait(b"i=8726102,c=");print("PASS PTY Ghostty protocol PNG preview")
 finally:s.close()
 gif=imgs/"sample.gif";gif.write_bytes(bytes.fromhex("47494638396101000100800000ffffff00000021f90401000000002c00000000010001000002024401003b"))
 for target in (paper,gif):
  s=Session(['nama',str(target)],p,True)
  try:
   s.wait(b"i=8726102,c=",7);print("PASS PTY Ghostty protocol static "+target.suffix)
  finally:s.close()
 table=p/"data.csv";table.write_text('name,count\n"my, label",12\n')
 html=p/"plain.html";html.write_text('<head><title>hidden</title></head><h1>Visible</h1><script>alert("DO NOT RUN")</script><img src="https://invalid.invalid/foo">')
 assert "my, label" in u.panel_lines(table,table.read_text(),35,4)[1]
 assert u.panel_lines(html,html.read_text(),35,4)==[html.read_text()]

 assert u.folder_preview(d,1)==([("branch","dir")],True)
 for i in range(270):(d/f"generated{i}").touch()
 assert u.folder_preview(d,4)[1]
 assert "DO_NOT_RECURSE" not in repr(u.folder_preview(d,4))
 symlink=p/"link";symlink.symlink_to(d);assert u.folder_preview(symlink,4) is None
 s=Session(['nama',str(pic)],p)
 try:s.wait("sample.png");print("PASS PTY plain-terminal PNG fallback")
 finally:s.close()
 print("PASS bounded folder preview, CSV quoting, raw HTML source, symlink refusal")


 from khat_document import csv_doc
 cases={b"\x1b[A":b"\x1b[A",b"\x1bOC":b"\x1b[C",b"\x1b[1D":b"\x1b[D",b"\x1b[1;1:3C":b"",b"\x1b[57417u":b"\x1b[D",b"\x1b[13u":b"\r"}
 for raw,canonical in cases.items():assert u.normalized_key(raw)==canonical
 stub=p/"stub-editor";stub.write_text('#!/bin/sh\nprintf "EDITOR_WAS_OPENED:%s:%s\\n" "${MICRO_RTL_PARENT_MDD:-0}" "$1"\n');stub.chmod(0o700)
 nav=p/"navtest";nav.mkdir();child=nav/"subdir";child.mkdir()
 leaf=child/"subleaf";leaf.mkdir();(leaf/"DO_NOT_RECURSE").touch();(child/"INSIDE_ONLY.md").write_text("# A")
 for left,right in [(b"\x1b[D",b"\x1b[C"),(b"\x1bOD",b"\x1bOC"),(b"\x1b[1D",b"\x1b[1C")]:
  s=Session([],nav,extras={"KHAT_RAW":str(stub)})
  try:
   s.wait("KHAT");s.key(left+b"\r");s.wait("EDITOR_WAS_OPENED")
  finally:s.close()
  s=Session([],nav,extras={"KHAT_RAW":str(stub)})
  try:
   s.wait("KHAT");s.key(left+right+b"\r");s.wait("INSIDE_ONLY.md")
   s.key(right);s.wait("DO_NOT_RECURSE")
   s.key(left);s.wait("INSIDE_ONLY.md")
  finally:s.close()
 print("PASS PTY arrows CSI/SS3/extended select expected visual card; Gard right enter and left parent",flush=True)
 tall=p/"scroll.csv"
 rows=[("column one","column two")]+[(f"ROW_{i:03d}_"+"X"*140,f"END_{i:03d}") for i in range(60)]
 with tall.open("w") as stream:
  import csv
  csv.writer(stream).writerows(rows)
 doc=csv_doc(tall.read_text(),".csv",u.cells)
 assert doc.row(1,u.visual,u.cells)[0]=="table_head"
 assert "END_059" in doc.row(62,u.visual,u.cells)[1]
 s=Session(['nama',tall.name],p,extras={"KHAT_RAW":str(stub)})
 try:
  frame=s.wait("ROW_000")
  assert "╭".encode() in frame and b"END_000" not in frame
  s.key(b"\x1b[C"*10);s.wait("END_000")
  s.key(b"\x1b[D"*10+b"\x1b[6~");s.wait("ROW_020")
  s.key(b"e");s.wait("EDITOR_WAS_OPENED:1:"+str(tall.resolve()))
 finally:s.close()
 print("PASS PTY scrollable two-axis CSV table and source editing",flush=True)
 tabs=p/"table.tsv";tabs.write_text("engine\tstatus\npreview\tWORKS_TSV\n")
 s=Session(['nama',tabs.name],p)
 try:s.wait("WORKS_TSV")
 finally:s.close()
 html.write_text("<h1>TITLE_HTML</h1><p>Body</p><pre>line one\nline two</pre><table><tr><th>Topic</th><th>Answer</th></tr><tr><td>offline</td><td>HTML_CELL</td></tr></table><script>JS_MUST_NOT_SURFACE</script><img src='https://invalid.invalid/not-requested' alt='LOCAL_ALT'>")
 s=Session(['nama',html.name],p,extras={"KHAT_RESUME_EDITOR":"1","KHAT_RAW":str(stub)})
 try:
  frame=s.wait("TITLE_HTML")
  assert b"<h1>" in frame and b"TITLE_HTML" in frame
  s.key(b"e");s.wait(b"\x1b[?1049l");s.p.wait(3)
  assert s.p.returncode==0
 finally:s.close()
 s=Session(['nama',str(pic)],p,extras={"KHAT_RAW":str(stub)})
 try:
  s.wait("sample.png");s.key(b"e")
  time.sleep(.15)
  captured=os.read(s.master,65536) if select.select([s.master],[],[],0)[0] else b""
  assert b"EDITOR_WAS_OPENED" not in captured and s.p.poll() is None
 finally:s.close()
 print("PASS PTY raw highlighted HTML, TSV, editor resume, and PNG refuses edit",flush=True)

 from khat_local import sanitized_svg
 assert u.normalized_key("ث".encode())==b"e"
 assert u.normalized_key("خ".encode())==b"o"
 assert u.normalized_key("؟".encode())==b"?"
 assert u.normalized_key("۱".encode())==b"1"
 assert u.normalized_key(b"\x1b[1579::101;5u")==b"\x05"
 svgroot=p/"vectors";svgroot.mkdir()
 vk=svgroot/"generated.svg"
 vk.write_text("<svg xmlns='http://www.w3.org/2000/svg' width='24' height='12'><defs><linearGradient id='g'><stop offset='0' stop-color='red'/><stop offset='1' stop-color='blue'/></linearGradient></defs><rect width='24' height='12' fill='url(#g)' onclick='ignored'/><script>NEVER</script><image href='file:///not-accessed'/><use href='#g'/></svg>")
 filtered=sanitized_svg(vk.read_bytes())
 assert b"url(#g)" in filtered and b"NEVER" not in filtered and b"file:///" not in filtered and b"onclick" not in filtered
 assert sanitized_svg(b'<!DOCTYPE svg []><svg/>') is None
 s=Session(['nama',str(vk)],p,True,extras={"KHAT_RAW":str(stub)})
 try:
  s.wait(b"i=8726102,c=",9)
  s.key("ث".encode());s.wait("EDITOR_WAS_OPENED:1:"+str(vk))
 finally:s.close()
 s=Session(['gard',str(svgroot)],p,True)
 try:
  s.wait(b"i=8726102,c=",9)
 finally:s.close()
 s=Session([],nav)
 try:
  s.wait("KHAT");s.key("۱".encode());s.wait("INSIDE_ONLY.md")
 finally:s.close()
 s=Session(['nama',str(tall)],p)
 try:
  s.wait("ROW_000");s.key("ت".encode()*10);s.wait("ROW_020")
 finally:s.close()
 print("PASS 1.0.1 SVG sanitization, Ghostty direct+Gard raster, editable Persian e, Persian card & scroll shortcuts",flush=True)
