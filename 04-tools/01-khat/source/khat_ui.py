#!/usr/bin/env python3
"""KHAT's small terminal landing and one-directory view. Python 3.9+, stdlib only."""
import base64, codecs, json, os, re, select, shutil, signal, stat, subprocess, sys, tempfile, termios, time, tty, unicodedata as ud
import csv, io, struct
from khat_local import SVG_LIMIT,sanitized_svg,translated_csi
from itertools import islice
from pathlib import Path
from bisect import bisect_left
from collections import OrderedDict
from functools import lru_cache
from khat_document import csv_doc

ESC="\x1b"; CSI=ESC+"["; ST=ESC+"\\"
MINT="38;2;148;226;213"; VIOLET="38;2;203;166;247"; MUTED="38;2;166;173;200"; FAINT="2"; PICK="48;2;49;50;68"
HOME=Path.home()
RAW=os.environ.get("KHAT_UI_SELF", str(HOME/".local/bin/khat"))
MDD=os.environ.get("KHAT_UI_VIEWER",str(HOME/".local/opt/khat/bin/mdd"))
LOGO=Path(os.environ.get("KHAT_LOGO",str(HOME/".local/opt/khat/share/logo.png")))
KITTY_KEYS=(os.environ.get("TERM_PROGRAM","").lower() in {"ghostty","kitty"} or bool(os.environ.get("KITTY_WINDOW_ID"))) and not os.environ.get("TMUX")
GRAPHICS=KITTY_KEYS and os.environ.get("KHAT_NO_GRAPHICS")!="1"
LOGOID=8726101; PREVIEWID=8726102
# Keep large cover art rich without making the picker cache unbounded.
PREVIEW_PNG_LIMIT=3*1024*1024
PREVIEW_CACHE_LIMIT=6*1024*1024
PREVIEW_CACHE_ITEMS=6
TEXT_LIMIT=8*1024*1024
DIR_PREVIEW_LIMIT=256
STATIC_LIMIT=64*1024*1024
STATIC_IMAGES={".svg",".png",".jpg",".jpeg",".gif",".webp",".heic",".avif",".tif",".tiff",".bmp"}
STATIC_FORMATS=STATIC_IMAGES|{".pdf"}
HTML={".html",".htm"}
TABULAR={".csv",".tsv"}

GITHUB="https://github.com/pouyaxbr"
VERSION=os.environ.get("KHAT_VERSION","1.0.1")
MENU_KEY=b"\x1c"; MENU_LABEL="Ctrl+\\"
RETURN_MENU=os.environ.get("KHAT_MENU_ACTIVE")=="1"
NERD=os.environ.get("TERM_PROGRAM","").lower()=="ghostty" and os.environ.get("KHAT_PLAIN_ICONS")!="1"
ICON_SETS=(
 (".json .jsonc .jsonl", "\ue60b", "{}"), (".yaml .yml .toml .ini .conf .cfg .env", "\ue615", "⚙"),
 (".py .pyi", "\ue606", "ₚ"), (".js .jsx .cjs .mjs", "\ue60c", "ʲ"), (".ts .tsx", "\ue628", "ᵀ"),
 (".css .scss .less", "\ue614", "#"), (".html .htm .xml", "\ue60e", "‹›"),
 (".sh .zsh .bash .fish .ps1", "\ue795", "❯"), (".go", "\ue627", "ɢ"), (".rs", "\ue7a8", "ʀ"),
 (".sql .db .sqlite .sqlite3", "\ue706", "◉"), (".csv .tsv", "\uf0ce", "▦"),
 (".pdf", "\uf1c1", "▣"), (".png .jpeg .jpg .gif .svg .heic .webp .avif .ico", "\uf1c5", "▧"),
 (".zip .gz .tar .rar .7z .dmg", "\uf1c6", "▤"), (".mp4 .mov .mkv .webm", "\uf1c8", "▶"),
 (".mp3 .wav .flac .m4a", "\uf1c7", "♫"), (".gitignore .gitattributes", "\ue702", "⑂"),
 (".c .cpp .h .hpp .java .rb .lua .swift .kt .php .zig", "\uf121", "‹›"),
)
ICONS={ext:(nf,plain) for exts,nf,plain in ICON_SETS for ext in exts.split()}
def icon_for(name,kind):
 if kind=="dir": mark=("\uf07b","▸") if name!=".." else ("\uf148","↰")
 elif kind=="md": mark=("\ue73e","↓")
 else: mark=ICONS.get(Path(name).suffix.lower(),ICONS.get(name.lower(),("\uf0f6","·") if kind!="-" else ("\uf05e","⊘")))
 return mark[0 if NERD else 1]
BAR="48;2;49;50;68"; BAR_FG="38;2;205;214;244"
try:
 if sys.platform=="darwin" and subprocess.run(["/usr/bin/defaults","read","-g","AppleInterfaceStyle"],capture_output=True,timeout=.18).stdout.strip()!=b"Dark":
  BAR="48;2;204;208;218"; BAR_FG="38;2;76;79;105"
  MINT="38;2;23;146;153"; VIOLET="38;2;136;57;239"; MUTED="38;2;92;95;119"; PICK=BAR
except (OSError,subprocess.TimeoutExpired):pass

MARKDOWN={".md",".markdown",".mkd",".mdown",".mdx",".qmd",".livemd"}
# Preserve logical order on terminals that already render BiDi, avoiding a
# second reorder. The override admits other BiDi terminals and diagnostic tests.
NATIVE_BIDI=os.environ.get("KHAT_NATIVE_BIDI","auto")
if NATIVE_BIDI=="auto":
 NATIVE_BIDI=os.environ.get("TERM_PROGRAM","").lower()=="apple_terminal"
else:
 NATIVE_BIDI=NATIVE_BIDI=="1"
FORMS={}
for code in list(range(0xfb50,0xfe00))+list(range(0xfe70,0xff00)):
 f=chr(code); parts=ud.decomposition(f).split()
 if len(parts)==2 and parts[0] in ("<isolated>","<final>","<initial>","<medial>"):
  c=chr(int(parts[1],16))
  if ud.category(c)=="Lo": FORMS.setdefault(c,{})[parts[0][1:-1]]=f

def safe(s):
 return "".join(c if not ud.category(c).startswith("C") or c in "\u200c\u200d" else "�" for c in s)

@lru_cache(maxsize=384)
def visual(text):
 """Terminal-cell Persian shaping. Keep source paths and subprocess args untouched."""
 text=safe(text)
 if NATIVE_BIDI or not any(ud.bidirectional(c) in ("AL","R") for c in text): return text
 def direction(c):
  b=ud.bidirectional(c)
  return -1 if b in ("AL","R") else 1 if b in ("L","EN","AN") else 0
 base=next((direction(c) for c in text if ud.bidirectional(c) in ("AL","R","L")),1)
 dirs=[direction(c) for c in text]
 following=[];last=base
 for d in reversed(dirs):
  following.append(last)
  if d:last=d
 following.reverse()
 last=base
 for i,d in enumerate(dirs):
  if not d:dirs[i]=last if last==following[i] else base
  last=dirs[i]
 next_nonmark=[];next_c=None
 for c in reversed(text):
  next_nonmark.append(next_c)
  if not ud.category(c).startswith("M"):next_c=c
 next_nonmark.reverse()
 def joins(c,w): return c in ("ـ","\u200d") or w in FORMS.get(c,{})
 glyphs=[]; prior=None
 for i,c in enumerate(text):
  if ud.category(c).startswith("M"):
   if glyphs: glyphs[-1][0]+=c
   continue
  forms=FORMS.get(c,{})
  upcoming=next_nonmark[i]
  before=prior is not None and joins(prior,"initial") and joins(c,"final")
  after=upcoming is not None and joins(c,"initial") and joins(upcoming,"final")
  f=forms.get("medial" if before and after else "final" if before else "initial" if after else "isolated",c)
  glyphs.append([f if c not in "\u200c\u200d" else "",dirs[i]])
  prior=c
 runs=[]
 for g,d in glyphs:
  if not runs or runs[-1][0]!=d: runs.append((d,[]))
  runs[-1][1].append(g)
 if base<0: runs.reverse()
 mirror=str.maketrans("()[]{}<>«»",")(][}{><»«")
 return "".join("".join(g.translate(mirror) for g in gs[::-1]) if d<0 else "".join(gs) for d,gs in runs)

def cells(s):
 return sum(0 if ud.category(c).startswith("M") else 2 if ud.east_asian_width(c) in "WF" else 1 for c in s)

def cut(s,w):
 if w<=0:return ""
 if cells(s)<=w:return s
 out=[];used=0
 for c in s:
  cw=cells(c)
  if used+cw>=w:break
  out.append(c);used+=cw
 return "".join(out)+"…"

def slice_cells(s,left,width):
 out=[];pos=0;limit=left+width
 for c in s:
  n=cells(c)
  if not n:
   if out:out.append(c)
   continue
  end=pos+n
  if end>limit:break
  if pos>=left:out.append(c)
  elif end>left:out.append(" "*(end-left))
  pos=end
 return "".join(out)

def at(y,x,s,style="",w=120):
 if y<1 or x<1 or w<1:return ""
 return f"{CSI}{y};{x}H"+(f"{CSI}{style}m" if style else f"{CSI}0m")+cut(s,w)+f"{CSI}0m"

def deletion(n):
 return f"{ESC}_Ga=d,d=I,i={n},q=2;{ST}"

def kitten(data,n,x,y,w,h):
 if not data or not data.startswith(b"\x89PNG\r\n\x1a\n"): return ""
 enc=base64.b64encode(data).decode("ascii"); pieces=[enc[i:i+4096] for i in range(0,len(enc),4096)]
 result=f"{CSI}{y};{x}H"
 for i,piece in enumerate(pieces):
  more=int(i<len(pieces)-1)
  ctl=f"a=T,t=d,f=100,i={n},c={w},r={h},C=1,q=2,m={more}" if not i else f"m={more}"
  result+=f"{ESC}_G{ctl};{piece}{ST}"
 return result

def send(s):
 sys.stdout.write(s);sys.stdout.flush()

class Terminal:
 def __enter__(self):
  self.fd=sys.stdin.fileno();self.old=termios.tcgetattr(self.fd)
  tty.setraw(self.fd)
  self.kitty=KITTY_KEYS
  send(f"{CSI}?1049h{CSI}?25l{CSI}?1000h{CSI}?1006h"+(f"{CSI}>5u" if self.kitty else ""))
  return self
 def __exit__(self,typ,val,tb):
  try:
   send((f"{CSI}<u" if self.kitty else "")+(deletion(LOGOID)+deletion(PREVIEWID) if GRAPHICS else "")+f"{CSI}?1006l{CSI}?1000l{CSI}0m{CSI}?25h{CSI}?1049l")
  finally: termios.tcsetattr(self.fd,termios.TCSADRAIN,self.old)

def bounded(path,limit):
 try:
  fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0))
  with os.fdopen(fd,"rb") as f:
   if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):return None
   return f.read(limit)
 except OSError:return None

def decode_text(data):
 if data is None or data.startswith((b"%PDF-",b"PK\x03\x04",b"\x89PNG",b"GIF87a",b"GIF89a")):return None
 enc="utf-16" if data.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig"
 try:text=codecs.getincrementaldecoder(enc)(errors="strict").decode(data,final=False)
 except UnicodeError:return None
 if "\x00" in text:return None
 if len(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]",text))>max(1,len(text)//10):return None
 return text

def kind(e,read=True):
 try:
  # Symlinks and special files are shown but never followed automatically.
  if e.is_dir(follow_symlinks=False):return "dir"
  if not e.is_file(follow_symlinks=False):return "-"
 except OSError:return "-"
 suffix=Path(e.name).suffix.lower()
 if suffix in STATIC_FORMATS:return "static"
 if suffix in {".zip",".gz",".tar",".rar",".7z",".mp3",".mp4",".mov",".dmg",".app",".exe"}:return "-"
 if read and decode_text(bounded(e.path,1024)) is None:return "-"
 return "md" if suffix in MARKDOWN else "txt"

def contents(path,limit=16384):
 return decode_text(bounded(path,limit))

def list_level(path):
 with os.scandir(path) as entries:
  result=[(e.name,kind(e)) for e in entries]
 result.sort(key=lambda i:(i[1]!="dir",i[0].casefold(),i[0]))
 return [("..","dir")]+result if path.parent!=path else result

def folder_preview(path,limit):
 # The panel only samples immediate children, never inspects file contents,
 # and refuses symlinks. Big directories remain cheap even when scrolling.
 try:
  if not stat.S_ISDIR(path.lstat().st_mode):return None
  with os.scandir(path) as entries:
   sample=list(islice(entries,DIR_PREVIEW_LIMIT+1))
  clipped=len(sample)>DIR_PREVIEW_LIMIT
  rows=sorted(((e.name,kind(e,False)) for e in sample[:DIR_PREVIEW_LIMIT]),
              key=lambda i:(i[1]!="dir",i[0].casefold(),i[0]))
  return rows[:limit], clipped or len(rows)>limit
 except OSError:return None

def panel_lines(path,text,width,rows):
 suffix=path.suffix.lower()
 if suffix in TABULAR:
  try:
   reader=csv.reader(io.StringIO(text),delimiter="\t" if suffix==".tsv" else ",")
   table=[line[:6] for line in islice(reader,rows)]
   if table:
    cols=max(1,max(map(len,table)));w=max(1,(width-(cols-1)*3)//cols)
    return [" │ ".join(cut(safe(value.replace("\n"," ")),w).ljust(w) for value in line) for line in table]
  except csv.Error:pass
 return text.split("\n")[:rows]

def readable_line(line,is_markdown):
 if not is_markdown:return line,False
 heading=bool(re.match(r"^#{1,6} ",line))
 line=re.sub(r"^#{1,6} ","",line)
 line=re.sub(r"!\[([^\]]*)\]\([^)]*\)",lambda m:"[تصویر: "+m[1]+"]",line)
 line=re.sub(r"\[([^\]]+)\]\([^)]*\)",r"\1",line)
 line=re.sub(r"(\*\*|__)\s*(.*?)\s*\1",r"\2",line)
 return line,heading

def png_size(data):
 if not data or len(data)<24 or data[:8]!=b"\x89PNG\r\n\x1a\n" or data[12:16]!=b"IHDR":return None
 w,h=struct.unpack(">II",data[16:24])
 return (w,h) if 0<w<=3200 and 0<h<=3200 and w*h<=4_000_000 else None

def raster_command(src,dest):
 """Static thumbnails only. Optional platform tools; HTML never enters here."""
 ext=src.suffix.lower()
 if ext==".pdf":
  ppm=shutil.which("pdftoppm")
  if ppm:return [ppm,"-f","1","-l","1","-scale-to","840","-singlefile","-png",str(src),str(dest.with_suffix(""))]
  if sys.platform=="darwin":
   return ["/usr/bin/sips","-s","format","png","-Z","840",str(src),"--out",str(dest)]
 if ext in STATIC_IMAGES:
  if sys.platform=="darwin":
   return ["/usr/bin/sips","-s","format","png","-Z","840",str(src),"--out",str(dest)]
  magic=shutil.which("magick")
  if magic:return [magic,"-limit","memory","48MiB","-limit","map","96MiB",str(src)+"[0]","-thumbnail","840x840",str(dest)]
 return None

# CSI directions, application-cursor (SS3) sequences, and enhanced
# keys emitted by terminals using the Kitty protocol share one map.
def normalized_key(key):
 if re.fullmatch(rb"\x1bO[ABCDHF]",key):return b"\x1b["+key[-1:]
 m=re.fullmatch(rb"\x1b\[1(?:;1(?::([123]))?)?([ABCDHF])",key)
 if m:return b"" if m[1]==b"3" else b"\x1b["+m[2]
 m=re.fullmatch(rb"\x1b\[(13|27|127|57414|57417|57418|57419|57420|57423|57424)(?:;1(?::([123]))?)?u",key)
 if not m:return translated_csi(key)
 if m[2]==b"3":return b""
 return {b"13":b"\r",b"27":b"\x1b",b"127":b"\x7f",b"57414":b"\r",b"57417":b"\x1b[D",b"57418":b"\x1b[C",b"57419":b"\x1b[A",b"57420":b"\x1b[B",b"57423":b"\x1b[H",b"57424":b"\x1b[F"}[m[1]]

class UI:
 def __init__(self,mode,path):
  self.mode=mode;self.can_land=mode=="landing";self.path=path
  self.items=[];self.index=0;self.offset=0;self.option=0;self.help=False;self.notice=""
  self.closed=False;self.buf=b"";self.want=None;self.opened=None
  self.logo=None;self.preview=None;self.preview_key=None;self.pending=None;self.rendered=None;self.proc=None
  self.old_size=None;self.dirty=True;self.painted_img=None;self.force=True; self.text_cache=None
  self.last_click=None;self.text_path=None;self.text_lines=[];self.scroll=0
  self.renders=OrderedDict();self.render_bytes=0;self.enabled=[];self.credit_hit=None
  self.menu_hit=None;self.menu_return=None
  self.syntax=OrderedDict();self.syntax_job=None;self.syntax_key=None
  self.direct=mode=="open";self.text_stamp=None;self.next_text_poll=0;self.dir_cache=None
  self.document=None;self.horizontal=0;self.doc_width=0
  if self.direct:
   self.mode="still" if path.suffix.lower() in STATIC_FORMATS else "text"
   self.text_path=path;self.path=path.parent
   if self.mode=="text":self.refresh_text()
  if GRAPHICS:
   try:
    with LOGO.open("rb") as f: png=f.read(1024*1024+1)
    if len(png)<=1024*1024 and png.startswith(b"\x89PNG\r\n\x1a\n"): self.logo=png
   except OSError:pass
  if mode=="browser": self.load(path)
 def load(self,new,highlight=None):
  try: rows=list_level(new)
  except OSError:
   self.notice="این پوشه باز نشد";self.dirty=True;return
  self.path=new;self.items=rows;self.offset=0;self.index=0;self.notice=""
  self.enabled=list(range(len(rows)));self.last_click=None
  self.cancel()
  if highlight:
   self.index=next((i for i,(n,k) in enumerate(rows) if n==highlight),0)
  elif len(rows)>1 and rows[0][0]=="..":
   self.index=1
  self.step(0);self.dirty=True
 def cancel_syntax(self):
  if self.syntax_job is not None:
   proc=self.syntax_job[0]
   if proc is not None:
    try:proc.kill()
    except OSError:pass
    proc.wait()
   self.syntax_job=None
  self.syntax_key=None
 def cancel(self):
  self.cancel_syntax()
  if self.proc is not None:
   try:self.proc.kill()
   except OSError:pass
   self.proc.wait();self.proc=None
  self.preview=None;self.preview_key=None;self.rendered=None;self.pending=None;self.text_cache=None
 def step(self,delta):
  if self.mode=="landing":
   self.option=(self.option+delta)%2;self.dirty=True;return
  if self.mode=="text":
   self.scroll=max(0,min(self.scroll+delta,max(0,self.text_count()-max(1,self.old_size.lines-6))))
   self.dirty=True;return
  old=self.index
  if not self.items:return
  valid=self.enabled
  if not valid:return
  i=min(bisect_left(valid,self.index),len(valid)-1)
  self.index=valid[max(0,min(i+delta,len(valid)-1))]
  if self.index!=old:self.cancel();self.notice=""
  self.dirty=True
 def select(self):
  if self.mode=="landing":
   if self.option==0:
    self.mode="browser"
    if self.menu_return is None or not self.items:self.load(self.path)
    self.menu_return=None
   else:self.want=[RAW,"negar"]
   self.force=True;self.dirty=True;return
  if self.mode=="guide":self.enter_browser();return
  if self.mode in ("text","still") or not self.items:return
  name,key=self.items[self.index]
  if key=="-":
   self.notice="پیش‌نمایش موجود نیست  |  o برای باز کردن";self.dirty=True;return
  src=self.path/name
  if key=="dir":
   if name=="..": self.up()
   else:self.load(src)
  elif key=="static":
   self.cancel();self.mode="still";self.text_path=src;self.force=True;self.dirty=True
  elif contents(src) is None:
   self.notice="این فایل قابل خواندن نیست";self.dirty=True
  elif key=="md":
   self.want=[RAW,"nama",str(src)]
  else:
   self.cancel();self.mode="text";self.text_path=src;self.scroll=0;self.horizontal=0
   self.refresh_text();self.force=True;self.dirty=True
 def enter_browser(self):
  self.mode="browser";self.menu_return=None
  if not self.items:self.load(self.path)
  self.force=True;self.dirty=True
 def text_identity(self):
  try:
   st=self.text_path.lstat()
   return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns) if stat.S_ISREG(st.st_mode) else None
  except OSError:return None
 def text_count(self):return len(self.document) if self.document is not None else len(self.text_lines)
 def refresh_text(self):
  self.text_stamp=self.text_identity()
  raw=bounded(self.text_path,TEXT_LIMIT+1)
  text=decode_text(raw[:TEXT_LIMIT] if raw else raw)
  self.text_source=text if raw is not None and len(raw)<=512*1024 else None
  suffix=self.text_path.suffix.lower()
  self.document=csv_doc(text,suffix,cells) if text is not None and suffix in TABULAR else None
  self.text_lines=[] if self.document is not None else text.split("\n") if text is not None else ["خواندن این فایل ممکن نشد"]
  self.text_clipped=bool(raw and len(raw)>TEXT_LIMIT)
  if self.text_clipped and self.document is None:self.text_lines.append("[نمایش تا ۸ مگابایت؛ برای خواندن فایل بزرگ‌تر، آن را بیرون از خط باز کنید.]")
  self.scroll=max(0,min(self.scroll,max(0,self.text_count()-max(1,(self.old_size.lines if self.old_size else 25)-6))))
 def maybe_refresh_text(self):
  if self.mode!="text" or time.monotonic()<self.next_text_poll:return
  self.next_text_poll=time.monotonic()+.35
  if self.text_identity()!=self.text_stamp:
   self.cancel_syntax();self.refresh_text();self.dirty=True
 def directory_panel(self,p,height):
  try:stamp=p.lstat()
  except OSError:return None
  key=(p,stamp.st_ino,stamp.st_mtime_ns,height)
  if self.dir_cache is None or self.dir_cache[0]!=key:self.dir_cache=(key,folder_preview(p,height))
  return self.dir_cache[1]
 def external_open(self,p):
  op="/usr/bin/open" if sys.platform=="darwin" else shutil.which("xdg-open")
  try:real_file=stat.S_ISREG(p.lstat().st_mode)
  except OSError:real_file=False
  if not op or not real_file:return
  try:subprocess.Popen([op,str(p)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  except OSError:self.notice="باز کردن فایل ممکن نشد";self.dirty=True
 def up(self):
  if self.path.parent!=self.path:self.load(self.path.parent,self.path.name)
  elif self.can_land:self.mode="landing";self.cancel();self.force=True;self.dirty=True
 def go_home(self):
  if self.mode=="landing":return
  self.menu_return=self.mode;self.mode="landing";self.help=False
  self.cancel();self.force=True;self.dirty=True
 def back(self):
  if self.help:self.help=False;self.force=True
  elif self.mode=="landing" and self.menu_return:
   self.mode=self.menu_return;self.menu_return=None;self.force=True
  elif self.mode=="guide":
   self.mode="landing";self.force=True
  elif self.mode in ("text","still"):
   if self.direct:self.closed=True
   else:self.mode="browser";self.cancel_syntax();self.force=True
  elif self.mode=="browser" and self.can_land:
   self.mode="landing";self.cancel();self.force=True
  else:self.closed=True
  self.dirty=True
 def handle(self,k):
  k=normalized_key(k)
  if not k:return
  rows=self.old_size.lines
  if k in (b"\x03",b"\x11",b"q"):
   if self.mode in ("text","still","guide") and k!=b"\x03":self.back()
   else:self.closed=True
   return
  if k in (b"?",b"\x1f"):self.help=not self.help;self.force=True;self.dirty=True;return
  if k==b"\x1b":self.back();return
  if (k==MENU_KEY or re.fullmatch(rb"\x1b\[92;5(?::1)?u",k)) and self.mode!="landing":self.go_home();return
  if self.help and self.mode=="landing" and k==b"n":
   self.help=False;self.mode="guide";self.force=True;self.dirty=True;return
  if self.help:return
  if self.mode=="guide" and k in (b"g",b"\x1b[C"):self.enter_browser();return
  if self.mode=="guide" and k in (b"\x7f",b"\x1b[D"):self.back();return
  if self.mode=="still" and k in (b"o",b"\x0f"):self.external_open(self.text_path);return
  if self.mode=="still" and self.text_path.suffix.lower()==".svg" and k in (b"e",b"\x05"):
   if os.environ.get("KHAT_RESUME_EDITOR")=="1":self.closed=True
   else:self.want=[RAW,"negar",str(self.text_path)]
   return
  if self.mode=="browser" and k in (b"o",b"\x0f") and self.items:
   name,key=self.items[self.index]
   if key!="dir":self.external_open(self.path/name)
   return
  if self.mode=="landing" and k==b"g":self.open_profile();return
  if self.mode=="text" and k in (b"e",b"\x05"):
   if os.environ.get("KHAT_RESUME_EDITOR")=="1":self.closed=True
   else:self.want=[RAW,"negar",str(self.text_path)]
   return
  if self.mode=="text" and k in (b"o",b"\x0f"):
   self.external_open(self.text_path);return
  if self.mode=="text" and self.document is not None:
   if k in (b"\x1b[D",b"\x1b[C"):
    move=8 if k.endswith(b"C") else -8
    self.horizontal=max(0,min(self.horizontal+move,max(0,self.doc_width-self.old_size.columns+6)))
    self.dirty=True;return
   if k in (b"\x1b[H",b"\x1b[F"):
    self.scroll=0 if k.endswith(b"H") else max(0,self.text_count()-(rows-6))
    self.dirty=True;return
  if self.mode=="text" and k in (b"h",b"\x7f",b"\x1b[D"):
   self.back();return
  if k in (b"\r",b"\n") or self.mode=="browser" and k==b"\x1b[C":self.select();return
  if k in (b"\x1b[A",b"\x1bOA",b"k"):self.step(-1);return
  if k in (b"\x1b[B",b"\x1bOB",b"j"):self.step(1);return
  if k in (b"\x1b[5~",b"\x1b[6~"):self.step((rows-6)*(1 if k==b"\x1b[6~" else -1));return
  if k in (b"h",b"\x7f",b"\x1b[D") and self.mode=="browser":self.up();return
  if k in (b"1",b"2") and self.mode=="landing":
   self.option=int(k)-1;self.select();return
  if k in (b"\x1b[D",b"\x1b[C") and self.mode=="landing":
   # Right-hand card is Gard (index 0), left-hand card Negar (index 1).
   self.option=0 if k.endswith(b"C") else 1;self.dirty=True;return
  m=re.fullmatch(rb"\x1b\[<(\d+);(\d+);(\d+)([mM])",k)
  if not m or m[4]!=b"M":return
  button,x,y=(int(m[g]) for g in (1,2,3))
  if button in (64,65):self.step(-2 if button==64 else 2);return
  if button!=0:return
  if self.menu_hit:
   yy,x0,x1=self.menu_hit
   if y==yy and x0<=x<=x1:self.go_home();return
  if self.mode=="landing":
   if self.credit_hit:
    yy,x0,x1=self.credit_hit
    if y==yy and x0<=x<=x1:self.open_profile();return
   for i,yy,x0,x1 in self.landing_hits:
    if y==yy and x0<=x<=x1:self.option=i;self.select();return
  elif self.mode=="browser" and x<=self.list_w and 5<=y<rows-1:
   i=self.offset+y-5
   if i>=len(self.items):return
   if self.last_click and self.last_click[0]==i and time.monotonic()-self.last_click[1]<.5:
    self.last_click=None;self.select()
   else:
    if i!=self.index:self.index=i;self.cancel()
    self.last_click=(i,time.monotonic());self.dirty=True
 def open_profile(self):
  opener="/usr/bin/open" if sys.platform=="darwin" else shutil.which("xdg-open")
  if not opener:return
  try:subprocess.Popen([opener,GITHUB],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  except OSError:self.notice="باز کردن گیت‌هاب ممکن نشد";self.dirty=True
 def input(self,data):
  self.buf+=data
  while self.buf:
   if not self.buf.startswith(b"\x1b[") and not self.buf.startswith(b"\x1bO"):
    first=self.buf[0]
    length=4 if 0xF0<=first<=0xF4 else 3 if 0xE0<=first<=0xEF else 2 if 0xC2<=first<=0xDF else 1
    if len(self.buf)<length:return
    k=self.buf[:length];self.buf=self.buf[length:];self.handle(k);continue
   m=re.match(rb"\x1b(?:\[[0-?]*[ -/]*[@-~]|O.)",self.buf)
   if not m:
    if len(self.buf)>80:self.buf=b""
    return
   k=m[0];self.buf=self.buf[len(k):];self.handle(k)
 def update_preview(self,c,r):
  still=self.mode=="still"
  if not GRAPHICS or self.help or r<15 or (not still and (self.mode!="browser" or self.list_w+26>c or not self.items)):
   if self.proc is not None or self.preview is not None:self.cancel()
   return
  name,key=(self.text_path.name,"static") if still else self.items[self.index]
  if key not in ("md","static"):return
  file=self.text_path if still else self.path/name
  try: stamp=os.stat(file,follow_symlinks=False); s=stamp.st_size
  except OSError:
   if self.preview_key is not None:self.cancel();self.dirty=True
   return
  if not stat.S_ISREG(stamp.st_mode) or s>(2*1024*1024 if key=="md" else STATIC_LIMIT):
   if self.preview_key is not None:self.cancel();self.dirty=True
   return
  width=min(c-6 if still else c-self.list_w-4,120);height=min(r-7,35)
  token=(file,width,height,stamp.st_mtime_ns,stamp.st_size,stamp.st_ino)
  if token!=self.preview_key:
   self.cancel();self.preview_key=token
   if token in self.renders:
    self.renders.move_to_end(token);self.preview=self.renders[token];self.dirty=True
   elif key=="static" or contents(file) is not None:self.pending=time.monotonic()+.12
  if self.pending is not None and time.monotonic()>=self.pending:
   self.pending=None
   src,width,height,*_=token
   if key=="static" and src.suffix.lower()==".png":
    raw=bounded(src,PREVIEW_PNG_LIMIT+1)
    if raw and len(raw)<=PREVIEW_PNG_LIMIT and png_size(raw):
     self.preview=self.fit_static(raw,width,height)
     self.remember_render(token,self.preview);self.dirty=True;return
   self.rendered=Path(self.tmp)/"preview.png"
   self.rendered.unlink(missing_ok=True)
   is_svg=key=="static" and src.suffix.lower()==".svg"
   if is_svg:
    safe_svg=sanitized_svg(bounded(src,SVG_LIMIT+1))
    if safe_svg is None:
     self.notice="پیش‌نمایش اس‌وی‌جی در دسترس نیست";self.dirty=True;return
    clean=Path(self.tmp)/"preview-vector.svg"
    clean.write_bytes(safe_svg)
    cmd=[MDD,"--khat-svg",str(self.rendered)]
   else:
    cmd=([MDD,"--render",str(self.rendered),"--cols",str(width),"--rows",str(height),str(src)] if key=="md" else raster_command(src,self.rendered))
   if not cmd:return
   try:
    with open(clean if is_svg else os.devnull,"rb") as stream:
     self.proc=subprocess.Popen(cmd,stdin=stream,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,"MDDOG_TERMINAL_BACKGROUND":"1"})
    self.started=time.monotonic()
   except OSError:self.proc=None
  if self.proc is not None:
   rc=self.proc.poll()
   if rc is None and time.monotonic()-self.started>6:
    self.proc.kill();self.proc.wait();rc=1
   if rc is not None:
    self.proc=None
    if rc==0:
     try:
      with self.rendered.open("rb") as f:b=f.read(PREVIEW_PNG_LIMIT+1)
      if len(b)<=PREVIEW_PNG_LIMIT and b.startswith(b"\x89PNG\r\n\x1a\n"):
       if key=="md":self.preview=(b,width,height)
       elif png_size(b):self.preview=self.fit_static(b,width,height)
       if self.preview:self.remember_render(token,self.preview)
     except OSError:pass
    self.dirty=True
 def fit_static(self,data,width,height):
  x,y=png_size(data)
  w=max(1,min(width,int(height*2*x/y),x//8))
  h=max(1,min(height,round(w*y/(2*x))))
  return data,w,h
 def remember_render(self,token,preview):
  prior=self.renders.pop(token,None)
  if prior is not None:self.render_bytes-=len(prior[0])
  self.renders[token]=preview;self.render_bytes+=len(preview[0])
  while len(self.renders)>PREVIEW_CACHE_ITEMS or self.render_bytes>PREVIEW_CACHE_LIMIT:
   _,old=self.renders.popitem(last=False);self.render_bytes-=len(old[0])
 def preview_text(self,path):
  try:
   stamp=os.stat(path,follow_symlinks=False)
   key=(path,stamp.st_ino,stamp.st_mtime_ns,stamp.st_ctime_ns,stamp.st_size)
  except OSError:return None
  if self.text_cache is None or self.text_cache[0]!=key:self.text_cache=(key,contents(path))
  return self.text_cache[1]
 def update_syntax(self,c):
  src=None
  if not self.help and self.mode=="text" and self.text_path.suffix.lower() not in TABULAR|MARKDOWN:
   src=self.text_path;width=c-5;data=self.text_source
  elif not self.help and self.mode=="browser" and c-self.list_w>=25 and self.items:
   name,k=self.items[self.index]
   if k=="txt" and (self.path/name).suffix.lower() not in TABULAR:
    src=self.path/name;width=c-self.list_w-3;data=self.preview_text(src)
  if src is None or data is None or width<1 or (NATIVE_BIDI and any(ud.bidirectional(c) in ("AL","R") for c in data)):
   if self.syntax_key is not None:self.cancel_syntax()
   return
  try:
   stamp=os.stat(src,follow_symlinks=False)
  except OSError:return
  key=(src,width,stamp.st_dev,stamp.st_ino,stamp.st_mtime_ns,stamp.st_ctime_ns,stamp.st_size,self.mode)
  if key!=self.syntax_key:
   self.cancel_syntax();self.syntax_key=key
   if key in self.syntax:self.syntax.move_to_end(key);return
   if not data:
    self.syntax[key]=[];return
   self.syntax_job=(None,time.monotonic()+.055,data,width,src)
  if self.syntax_job is None:return
  proc,deadline,payload,w,p=self.syntax_job
  if proc is None:
   if time.monotonic()<deadline:return
   try:
    with open(Path(self.tmp)/"syntax-in","wb") as target:target.write(payload.encode("utf-8"))
    with open(Path(self.tmp)/"syntax-in","rb") as stream,open(Path(self.tmp)/"syntax-out","wb") as out:
     proc=subprocess.Popen([os.environ["KHAT_SYNTAX_BIN"],"--khat-highlight",str(p),str(w),"16384" if self.mode=="text" else "120"],stdin=stream,stdout=out,stderr=subprocess.DEVNULL)
    self.syntax_job=(proc,time.monotonic()+3,None,0,None)
   except (OSError, KeyError):self.syntax_job=None
   return
  rc=proc.poll()
  if rc is None and time.monotonic()<deadline:return
  if rc is None:proc.kill();proc.wait();rc=1
  self.syntax_job=None
  if rc!=0:return
  try:
   with open(Path(self.tmp)/"syntax-out","rb") as results:
    rows=parse_syntax(results.read(6*1024*1024+1))
  except (OSError,ValueError,TypeError,KeyError):return
  self.syntax[key]=rows
  while len(self.syntax)>8:self.syntax.popitem(last=False)
  self.dirty=True
 def draw(self):
  c,r=self.old_size.columns,self.old_size.lines
  if c<36 or r<12:
   send(f"{CSI}2J"+at(1,1,"KHAT · Expand the terminal (q quits)",MINT,c));return
  force_paint=self.force
  s=f"{CSI}2J" if force_paint else ""
  self.force=False
  # Fill and align via cell coordinates, without a solid body background.
  def put(y,x,t,style="",w=None):
   nonlocal s
   if 1<=y<=r and 1<=x<=c:s+=at(y,x,t,style,min(w if w is not None else c,c-x+1))
  def styled(y,x,index,w):
   nonlocal s
   rows=self.syntax.get(self.syntax_key,())
   if index>=len(rows) or not rows[index]:return False
   for col,style,part in rows[index]:
    if col<w:s+=at(y,x+col,part,style,w-col)
   return True
  def html_raw(y,x,line,width):
   # Pure-text fallback when the native editor's highlighter is unavailable.
   # On mixed lines, keep the full logical string for a BiDi terminal.
   line=safe(line[:512].expandtabs(2))
   if any(ud.bidirectional(ch) in ("AL","R") for ch in line):
    put(y,x,visual(line),VIOLET if "<" in line else "",width);return
   offset=0
   for token in re.split(r"(<[^>]*>)",line):
    if offset>=width:break
    put(y,x+offset,token,MINT if token.startswith("<") else "",width-offset)
    offset+=cells(token)
  def row(y): 
   nonlocal s
   s+=f"{CSI}{y};1H{CSI}0m{CSI}2K"
  def center(y,t,style=""):
   t=visual(t);put(y,max(1,(c-cells(t))//2+1),t,style)
  def band(y,label,trail="",menu=False):
   put(y,1," "*max(1,c-1),BAR+";"+BAR_FG)
   label=visual(label)
   put(y,2,label,BAR+";"+MINT+";1",max(1,c-3))
   start=cells(label)+5
   if menu:
    button=" "+visual("خانه")+" "
    put(y,start,button,BAR+";"+BAR_FG+";4",cells(button))
    self.menu_hit=(y,start,start+cells(button)-1)
    start+=cells(button)+2
   if trail:
    room=c-start-1
    if room>=10:
     if cells(trail)>room:
      keep=[]
      for ch in reversed(trail):
       if cells("".join(keep))+cells(ch)>=room:break
       keep.append(ch)
      trail="…"+"".join(reversed(keep))
     put(y,max(start,c-cells(trail)-1),trail,BAR+";"+BAR_FG,room)
  def ribbon(pairs):
   parts=[k+" "+visual(l) for k,l in pairs]
   text="  │  ".join(parts)
   if cells(text)>c-4:text=" · ".join(k for k,_ in pairs)
   put(r-1,1," "*max(1,c-1),BAR+";"+BAR_FG)
   put(r-1,max(2,(c-cells(text))//2+1),text,BAR+";"+BAR_FG,c-3)
  def crumb(path):
   try: path=Path("~")/path.relative_to(HOME)
   except ValueError: pass
   return " › ".join(visual(x) for x in path.parts)
  image=None
  self.credit_hit=None;self.menu_hit=None
  quit_label="بازگشت" if RETURN_MENU else "خروج"
  if self.help:
   for y in range(1,r+1):row(y)
   name={"landing":"خط","text":"خط نما","still":"خط نما","browser":"خط گرد","guide":"خط نما"}[self.mode]
   trail=crumb(self.text_path if self.mode=="text" else self.path) if self.mode!="landing" else ""
   band(1,name,trail)
   accent=VIOLET if self.mode=="landing" else MINT
   lines=(
    ("← → / ↑ ↓", "انتخاب بخش"),("Enter", "باز کردن بخش انتخاب‌شده"),("1 / 2", "رفتن به خط گرد یا خط نگار"),("n", "راهنمای خط نما"),("g", "پروفایل سازنده در گیت‌هاب")
   ) if self.mode=="landing" else (("Esc","برگشت به خانه"),("g","رفتن به خط گرد")) if self.mode=="guide" else (("Esc","بازگشت"),("o / Ctrl+O","باز کردن با برنامهٔ سیستم")) if self.mode=="still" else (
    (("↑ ↓", "بالا و پایین رفتن"),("e / Ctrl+E", "ویرایش فایل اصلی"),("o / Ctrl+O", "باز کردن با برنامهٔ سیستم"),("Esc", "بازگشت"),(MENU_LABEL,"باز کردن منوی اصلی"))
    if self.mode=="text" else
    (("↑ ↓", "جابه‌جایی بین موارد قابل باز کردن"),("Enter", "باز کردن فایل یا ورود به پوشه"),("Backspace", "بازگشت به پوشهٔ بالایی"),(MENU_LABEL,"باز کردن منوی اصلی"),("Esc", "برگشت به صفحهٔ قبل"))
   )
   if self.mode=="text" and self.document is not None:lines=lines[:1]+(("← →","پیمایش افقی جدول"),)+lines[1:]
   if self.mode=="still" and self.text_path.suffix.lower()==".svg":lines=(("e / Ctrl+E","ویرایش منبع اس‌وی‌جی"),)+lines
   w=min(64,c-4);x=max(2,(c-w)//2+1);y=3
   put(y,x,"╭"+"─"*(w-2)+"╮",accent,w)
   put(y+1,x,"│"+" "*(w-2)+"│",accent,w);center(y+1,"راهنمای "+name,BAR+";"+accent+";1")
   for i,(k,l) in enumerate(lines[:max(0,r-9)]):
    yy=y+3+i
    put(yy,x,"│"+" "*(w-2)+"│",accent,w)
    put(yy,x+3,k,BAR+";"+accent+";1",13)
    rtl=visual(l);put(yy,max(x+15,x+w-cells(rtl)-3),rtl,BAR_FG,max(1,w-18))
   yy=min(r-3,y+3+len(lines))
   put(yy,x,"╰"+"─"*(w-2)+"╯",accent,w)
   ribbon((("Esc / F1","بستن راهنما"),("Ctrl+Q",quit_label)))
  elif self.mode=="landing":
   for y in range(1,r+1):row(y)
   band(1,"خط")
   top=max(2,(r-23)//2)
   compact=r<16
   if self.logo and r>=24 and GRAPHICS:
    lw=29;lh=8
    image=("logo",self.logo,LOGOID,(c-lw)//2+1,top,lw,lh)
    title=top+lh+1
   elif compact:
    title=3
   else:
    center(top+1,"━━  KHAT  ━━",VIOLET);title=top+3
   center(title,"خط",VIOLET+";1")
   center(title+1,"خواندن و نوشتن متن در ترمینال",MUTED)
   self.landing_hits=[]
   modes=(("۱  خط گرد","مرور و پیش‌نمایش فایل‌ها"),("۲  خط نگار","ویرایش مستقیم متن"))
   card=min(23,(c-4)//2);left=(c-(2*card+4))//2+1;right=left+card+4
   card_y=title+(3 if compact else 4)
   for i,((t,desc),x) in enumerate(zip(modes,(right,left))):
    style=(PICK+";"+MINT+";1") if i==self.option else MUTED
    put(card_y,x,visual(t).center(card),style,card)
    desc=visual(desc)
    put(card_y+1,x+max(0,(card-cells(desc))//2),desc,FAINT+";"+MUTED,card)
    self.landing_hits.extend(((i,card_y,x,x+card-1),(i,card_y+1,x,x+card-1)))
   version_y=r-3 if not compact else r-2
   credit_y=version_y-1
   author=visual("توسعه داده شده توسط پویا بهرامی")
   label=" GitHub ↗ "
   if credit_y>card_y+1:
    if cells(label)+cells(author)+4<=c:
     x=max(2,(c-cells(label)-cells(author)-2)//2+1)
     put(credit_y,x+cells(label)+2,author,MUTED)
     s+=f"{ESC}]8;;{GITHUB}{ST}"+at(credit_y,x,label,BAR+";"+MINT+";1",cells(label))+f"{ESC}]8;;{ST}"
     self.credit_hit=(credit_y,x,x+cells(label)-1)
    else:
     center(credit_y,"توسعه داده شده توسط پویا بهرامی",MUTED)
   if version_y>card_y+1:
    center(version_y,"نسخه: "+VERSION,FAINT+";"+MUTED)
   keys=[("← → / ↑ ↓","انتخاب"),("Enter","باز کردن"),("? / F1","راهنما")]
   if self.menu_return or RETURN_MENU:keys.append(("Esc","بازگشت"))
   ribbon(keys+[("Ctrl+Q",quit_label)])
  elif self.mode=="guide":
   for y in range(1,r+1):row(y)
   band(1,"خط نما",menu=True)
   center(3,"یک فایل باز کن و همون‌جا بخونش",MINT+";1")
   put(5,3,"khat README.md  ·  khat nama README.md",MUTED)
   put(7,3,"# "+visual("عنوان"),VIOLET)
   put(8,3,"**bold**  ·  [link](https://example.org)",MUTED)
   put(10 if r>13 else 9,3,visual("عنوان")+"  ·  bold  ·  link",MINT+";1")
   ribbon((("g / Enter","رفتن به خط گرد"),("Esc","برگشت")))
  elif self.mode=="still":
   for y in range(1,r+1):row(y)
   band(1,"خط نما",crumb(self.text_path),menu=True)
   put(2,3,visual(self.text_path.name),VIOLET,c-5)
   if self.preview:
    data,w,h=self.preview
    image=(self.preview_key,data,PREVIEWID,max(3,(c-w)//2),4,w,h)
   else:center(5,"پیش‌نمایش ثابت در این ترمینال یا برای این فایل در دسترس نیست",MUTED)
   keys=[("o / Ctrl+O","باز کردن با برنامهٔ سیستم"),("Esc","برگشت")]
   if self.text_path.suffix.lower()==".svg":keys.insert(0,("e / Ctrl+E","ویرایش منبع اس‌وی‌جی"))
   ribbon(keys)
  elif self.mode=="text":
   for y in range(1,r+1):row(y)
   band(1,"خط نما",crumb(self.text_path),menu=True)
   put(2,3,visual(self.text_path.name),VIOLET,c-5)
   if self.document is not None:
    roles={"title":MINT+";1","heading":VIOLET+";1","caption":MUTED+";2",
           "border":VIOLET,"quote":MUTED+";3","bullet":BAR_FG,
           "code":MUTED,"table_head":BAR+";"+MINT+";1","table_alt":MUTED}
    lines=[self.document.row(i,visual,cells) for i in range(self.scroll,min(self.text_count(),self.scroll+r-6))]
    self.doc_width=max([cells(text) for _,text in lines]+[0])
    self.horizontal=min(self.horizontal,max(0,self.doc_width-c+6))
    for y,(role,line) in enumerate(lines,4):
     put(y,3,slice_cells(line,self.horizontal,c-6),roles.get(role,""),c-6)
    if self.horizontal:put(2,c-6,"←",MUTED)
    if self.doc_width>self.horizontal+c-6:put(2,c-3,"→",MUTED)
    view_label=f"{self.scroll+1 if self.text_count() else 0} / {self.text_count()}"
    if self.text_clipped:view_label+="  ·  8 MiB"
    put(r,3,view_label,MUTED)
   else:
    for y,line in enumerate(self.text_lines[self.scroll:self.scroll+r-6],4):
     if not styled(y,3,self.scroll+y-4,c-5):
      markdown=self.text_path.suffix.lower() in MARKDOWN
      if self.text_path.suffix.lower() in HTML:html_raw(y,3,line,c-5)
      else:
       val,title=readable_line(line,markdown)
       put(y,3,visual(val[:512].expandtabs(2)),MINT+";1" if title else "",c-5)
   keys=[("↑ ↓","پیمایش"),("e / Ctrl+E","ویرایش"),("o / Ctrl+O","باز کردن با برنامهٔ سیستم")]
   if self.document is not None:keys.insert(1,("← →","پیمایش افقی"))
   ribbon(keys+[("? / F1","راهنما"),("Esc","بازگشت")])
  else:
   for y in range(1,r+1):row(y)
   band(1,"خط گرد",crumb(self.path),menu=True)
   put(2,3,visual("فایل‌ها"),VIOLET,c-5)
   self.list_w=max(25,min(c//2,58)) if c>=64 else c
   put(3,3,"─"*(self.list_w-3),FAINT)
   height=r-6
   if self.index<self.offset:self.offset=self.index
   if self.index>=self.offset+height:self.offset=self.index-height+1
   for y,(entry,k) in enumerate(self.items[self.offset:self.offset+height],5):
    i=self.offset+y-5;enabled=k!="-";active=i==self.index
    badge=icon_for(entry,k)
    label=("› " if active else "  ")+badge+" "+visual(entry)
    if k=="dir":label+="/"
    style=(PICK+";"+MINT+";1") if active else (VIOLET if k=="dir" else FAINT if not enabled else "")
    if active:label+= " "*max(0,self.list_w-cells(label))
    put(y,1,label,style,self.list_w)
   if c-self.list_w>=25:
    px=self.list_w+3
    for y in range(3,r-1):put(y,self.list_w+1,"│",FAINT)
    put(3,px,visual("پیش‌نمایش"),VIOLET)
    if self.items:
     name,k=self.items[self.index]
     put(4,px,visual(name),MINT,c-px)
     if k=="dir":
      part=self.directory_panel(self.path/name,max(0,r-9))
      if part is None:put(6,px,visual("این پوشه قابل خواندن نیست"),MUTED)
      else:
       children,more=part
       if not children:put(6,px,visual("پوشه خالیه"),MUTED)
       for yy,(child,ck) in enumerate(children,6):
        label=icon_for(child,ck)+" "+visual(child)+("/" if ck=="dir" else "")
        put(yy,px,label,VIOLET if ck=="dir" else MUTED,c-px)
       if more:put(r-3,px,visual("و چند مورد دیگه…"),MUTED,c-px)
     elif k=="static":
      if self.preview:
       data,w,h=self.preview
       image=(self.preview_key,data,PREVIEWID,px,5,w,h)
      else:put(6,px,visual("تصویر ثابت  |  Enter برای باز کردن"),MUTED,c-px)
     elif k=="-":put(6,px,visual("پیش‌نمایش موجود نیست  |  o برای باز کردن"),MUTED,c-px)
     elif k in ("txt","md"):
      p=self.path/name
      if self.preview and k=="md":
       data,w,h=self.preview
       image=(self.preview_key,data,PREVIEWID,px,5,w,h)
      else:
       val=self.preview_text(p)
       if val is None:put(6,px,"این فایل قابل خواندن نیست",MUTED)
       else:
        custom=p.suffix.lower() in TABULAR
        for i,line in enumerate(panel_lines(p,val,c-px,r-7),6):
         if k!="txt" or custom or not styled(i,px,i-6,c-px):
          if p.suffix.lower() in HTML:html_raw(i,px,line,c-px)
          else:put(i,px,visual(line[:512].expandtabs(2)),MINT if k=="md" and line.startswith("#") else "",c-px)
   ribbon((("",self.notice),) if self.notice else (("→ / Enter","باز کردن"),("← / Backspace","پوشهٔ بالایی"),(MENU_LABEL,"منوی اصلی"),("? / F1","راهنما"),("Ctrl+Q",quit_label)))
  key=image[0:1]+image[2:] if image else None
  # Erase an old placement on selection, view change, resize or before a child
  # program draws. Uploaded logo pixels stay transparent in Ghostty.
  if GRAPHICS and (image or key!=self.painted_img or force_paint):
   s+=deletion(LOGOID)+deletion(PREVIEWID)
   if image: s+=kitten(*image[1:])
   self.painted_img=key
  send(s)
 def run(self):
  with tempfile.TemporaryDirectory(prefix="khat-ui-") as tmp:
   self.tmp=tmp
   try:
    while not self.closed:
     self.painted_img=None;self.force=True;self.dirty=True
     with Terminal() as t:
      while not self.closed and self.want is None:
       size=shutil.get_terminal_size((100,25))
       if size!=self.old_size:
        self.old_size=size;self.dirty=True;self.force=True;self.cancel()
       self.list_w=max(25,min(size.columns//2,58)) if size.columns>=64 else size.columns
       self.maybe_refresh_text()
       self.update_preview(size.columns,size.lines)
       self.update_syntax(size.columns)
       if self.dirty:self.draw();self.dirty=False
       interval=.022 if self.proc is not None or self.pending is not None or self.syntax_job is not None else .10
       if select.select([t.fd],[],[],interval)[0]:
        data=os.read(t.fd,8192)
        if not data:self.closed=True;return
        if data==b"\x1b" and select.select([t.fd],[],[],.035)[0]:data+=os.read(t.fd,8192)
        self.input(data)
     if self.want:
      self.cancel()
      child_env=dict(os.environ)
      if self.mode in ("text","still") and self.want[1:2]==["negar"]:
       child_env["MICRO_RTL_PARENT_MDD"]="1"
      try:subprocess.run(self.want,check=False,env=child_env)
      except OSError:self.notice="باز کردن بخش انتخاب‌شده ممکن نشد"
      self.want=None
      if self.mode=="text":self.refresh_text()
   finally:self.cancel()

def parse_syntax(raw):
 if len(raw)>6*1024*1024:raise ValueError("syntax output too large")
 def color(value,bg):
  if type(value) is int and 0<=value<=255:
   if value<8:return str((40 if bg else 30)+value)
   if value<16:return str((100 if bg else 90)+value-8)
   return f"{48 if bg else 38};5;{value}"
  if isinstance(value,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",value):
   return f"{48 if bg else 38};2;"+";".join(str(int(value[i:i+2],16)) for i in (1,3,5))
  return ""
 rows=[]
 for line in json.loads(raw)["rows"]:
  runs=[]
  for run in line or ():
   col=run["x"];part=safe(run["text"]);mask=run.get("attrs",0)
   if not isinstance(col,int) or col<0:raise ValueError("invalid syntax position")
   styles=[color(run.get("fg"),False),color(run.get("bg"),True)]
   styles.extend(str(code) for bit,code in ((1,1),(2,5),(4,7),(8,4),(16,2),(32,3),(64,9)) if mask&bit)
   runs.append((col,";".join(x for x in styles if x),part))
  rows.append(runs)
 return rows

def main():
 if len(sys.argv)!=3 or sys.argv[1] not in ("landing","browser","open"):return 2
 mode=sys.argv[1]
 if mode=="open" and Path(sys.argv[2]).suffix.lower() not in STATIC_FORMATS and contents(sys.argv[2]) is None:
  print("KHAT: not a readable text file.",file=sys.stderr);return 2
 if not (sys.stdin.isatty() and sys.stdout.isatty()):print("KHAT requires a terminal.");return 2
 # Convert termination to normal unwinding so termios is restored.
 for sig in (signal.SIGTERM,signal.SIGHUP):
  signal.signal(sig,lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
 try:UI(mode,Path(os.path.abspath(sys.argv[2]))).run()
 except KeyboardInterrupt:return 130
 return 0
if __name__=="__main__":sys.exit(main())
