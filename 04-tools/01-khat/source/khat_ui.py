#!/usr/bin/env python3
"""KHAT's small terminal landing and one-directory view. Python 3.9+, stdlib only."""
import base64, codecs, json, os, re, select, shutil, signal, stat, subprocess, sys, tempfile, termios, time, tty, unicodedata as ud
import csv, io, shlex, struct
import khat_settings
import khat_gard_files as gard_files
from khat_local import SVG_LIMIT,sanitized_svg,translated_csi,reader_shortcut
from itertools import islice
from pathlib import Path
from bisect import bisect_left
from collections import OrderedDict
from functools import lru_cache
from khat_document import csv_doc
from khat_reader import (commit_detail_lines, rebase_in_progress,
 Row, auto_format, input_text, jump, parse, parse_commit_metadata, parse_diagnostics, parse_grep,
 parse_log, parse_paths, parse_pr, parse_status, read_stream, syntax_style,
)

ESC="\x1b"; CSI=ESC+"["; ST=ESC+"\\"
MINT="38;2;148;226;213"; VIOLET="38;2;203;166;247"; MUTED="38;2;166;173;200"; FAINT="2"; PICK="48;2;49;50;68"
HOME=Path.home()
RAW=os.environ.get("KHAT_UI_SELF", str(HOME/".local/bin/khat"))
MDD=os.environ.get("KHAT_UI_VIEWER",str(HOME/".local/opt/khat/bin/mdd"))
LOGO=Path(os.environ.get("KHAT_LOGO",str(HOME/".local/opt/khat/share/logo.png")))
KITTY_KEYS=(os.environ.get("TERM_PROGRAM","").lower() in {"ghostty","kitty"} or bool(os.environ.get("KITTY_WINDOW_ID"))) and not os.environ.get("TMUX")
GRAPHICS=KITTY_KEYS and os.environ.get("KHAT_NO_GRAPHICS")!="1"
LOGOID=8726101; PREVIEWID=8726102; HEADERID=8726103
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

GITHUB="https://github.com/pouyaxbr/nonavar/tree/main/04-tools/01-khat"
HOME_ACTIONS=(
 ("۱","خط گرد","مرور و پیش‌نمایش فایل‌ها","main"),
 ("۲","خط نگار","ویرایش مستقیم متن","main"),
 ("?","راهنما","آشنایی با ابزارها و میانبرها","help"),
 ("s","تنظیمات","انتخاب رفتار پیش‌فرض خط","settings"),
 ("q","خروج","بازگشت به خط فرمان","quit"),
)
HOME_ACTIONS_EN=(
 ("1","Khat Gard","Browse and preview files","main"),
 ("2","Khat Negar","Edit text files","main"),
 ("?","Help","Explore tools and shortcuts","help"),
 ("s","Settings","Choose how Khat behaves","settings"),
 ("q","Quit","Return to the command line","quit"),
)
HOME_LANG_KEY=khat_settings.HOME_LANG_KEY
home_language=khat_settings.home_language
save_home_language=khat_settings.save_home_language
setting_keys=khat_settings.preference_keys

VERSION=os.environ.get("KHAT_VERSION","2.0.0")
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

def search_fields(label):
 """Decode common rg options for display only, never for execution."""
 try: args=shlex.split(label)
 except ValueError:return "", ""
 if not args or Path(args[0]).name!="rg":return "", ""
 values={"-e":"query","--regexp":"query","-f":"query file","--file":"query file",
         "-g":"glob","--glob":"glob","--iglob":"glob (ignore case)",
         "-t":"type","--type":"type","-T":"exclude type","--type-not":"exclude type",
         "-m":"max matches","--max-count":"max matches","--max-depth":"max depth",
         "-E":"encoding","--encoding":"encoding","--sort":"sort","--sortr":"reverse sort"}
 flags={"-i":"ignore case","--ignore-case":"ignore case","-S":"smart case","--smart-case":"smart case",
        "-s":"case sensitive","--case-sensitive":"case sensitive","-F":"literal","--fixed-strings":"literal",
        "-w":"whole word","--word-regexp":"whole word","-x":"whole line","--line-regexp":"whole line",
        "--hidden":"hidden files","--no-ignore":"include ignored files","-u":"include ignored files",
        "--no-ignore-vcs":"ignore VCS rules off","-L":"follow links","--follow":"follow links",
        "-P":"PCRE2","--pcre2":"PCRE2","--no-unicode":"Unicode off"}
 args=iter(args[1:]); queries=[]; labels=[]; positional=[]
 while (arg:=next(args,None)) is not None:
  if arg=="--":positional.extend(args);break
  if not arg.startswith("-") or arg=="-":positional.append(arg);continue
  name,sep,value=arg.partition("=") if arg.startswith("--") else (arg,"","")
  if not name.startswith("--") and len(name)>2 and name[:2] in values:name,sep,value=name[:2],"=",name[2:]
  if name in values:
   value=value if sep else next(args,"")
   semantic=values[name]
   if semantic=="query":queries.append(shlex.quote(value))
   elif semantic=="query file":queries.append("@"+value)
   else:labels.append(f"{semantic}: {value}")
  elif name in flags:labels.append(flags[name])
  elif name not in ("--json","-n","--line-number"):labels.append(arg)
 if not queries and positional:queries.append(shlex.quote(positional.pop(0)))
 if positional:labels.append("in "+", ".join(positional))
 return "  OR  ".join(queries), "  ·  ".join(labels)

def safe(s):
 return "".join(c if not ud.category(c).startswith("C") or c in "\u200c\u200d" else "�" for c in s)

@lru_cache(maxsize=384)
def _visual(text, indexed=False):
 """Terminal-cell Persian shaping. Keep source paths and subprocess args untouched."""
 text=safe(text)
 if NATIVE_BIDI or not any(ud.bidirectional(c) in ("AL","R") for c in text):
  return list(enumerate(text)) if indexed else text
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
  glyphs.append([f if c not in "\u200c\u200d" else "",dirs[i],i])
  prior=c
 runs=[]
 for g,d,i in glyphs:
  if not runs or runs[-1][0]!=d: runs.append((d,[]))
  runs[-1][1].append((i,g))
 if base<0: runs.reverse()
 mirror=str.maketrans("()[]{}<>«»",")(][}{><»«")
 order=[(i,g.translate(mirror) if d<0 else g) for d,gs in runs for i,g in (gs[::-1] if d<0 else gs)]
 return order if indexed else "".join(g for _,g in order)

def visual(text):
 return _visual(text)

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

def compact_label(s,w,separator=None):
 """Retain the filename and, when space permits, the first path segment."""
 if w<=0:return ""
 if cells(s)<=w:return s
 if w<=2:return cut(s,w)
 if separator and separator in s:
  head=s.split(separator,1)[0]
  if not head:head=separator
  tail=s.rsplit(separator,1)[-1]
  split=separator+"…"+separator if head!=separator else "…"+separator
  if cells(tail)<=w:
   if cells(head+split+tail)<=w:return head+split+tail
   if cells("…"+separator+tail)<=w:return "…"+separator+tail
   return tail
 # For a long unbroken filename, keep the extension and the name prefix.
 head=max(1,(w-1)//2)
 foot=w-1-head
 return slice_cells(s,0,head)+"…"+slice_cells(s,max(0,cells(s)-foot),foot)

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
   send((f"{CSI}<u" if self.kitty else "")+(deletion(LOGOID)+deletion(PREVIEWID)+deletion(HEADERID) if GRAPHICS else "")+f"{CSI}?1006l{CSI}?1000l{CSI}0m{CSI}?25h{CSI}?1049l")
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

def gard_status_rank(code,slot):
 # Conflicts > removals > unstaged edits > staged edits > untracked.
 if code=="!":return 5
 if code=="D":return 4
 if not code:return 0
 if code=="U":return 1
 return 3 if slot else 2

def gard_status_color(code,slot):
 light=BAR.startswith("48;2;204")
 if code in ("D","!"):return "38;2;151;23;53" if light else "38;2;243;139;168"
 if code=="U":return MUTED
 if slot:return "38;2;122;77;0" if light else "38;2;249;226;175"
 return "38;2;15;99;82" if light else MINT

def gard_git_marks(path,descendants=None,renamed=None,worktree=None):
 """Read Git porcelain with NUL separators; never split filenames on spaces."""
 try:
  cwd=path.resolve()
  opts=dict(cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            timeout=.6,check=True)
  git=["git","--no-optional-locks"]
  root=Path(os.fsdecode(subprocess.run(git+["rev-parse","--show-toplevel"],**opts).stdout.removesuffix(b"\n")))
  scope=cwd.relative_to(root)
  if worktree is not None:worktree.append(root)
  opts["cwd"]=root
  data=subprocess.run(git+["--literal-pathspecs","status","--porcelain=v1","-z",
    "--untracked-files=normal","--renames","--",str(scope)],**opts).stdout
 except (OSError,ValueError,subprocess.SubprocessError):return {}
 marks={}
 conflicts={b"DD",b"AU",b"UD",b"UA",b"DU",b"AA",b"UU"}
 parts=iter(data.split(b"\0"))
 for record in parts:
  if len(record)<4 or record[2:3]!=b" ":continue
  xy=record[:2]
  prior=next(parts,b"") if b"R" in xy or b"C" in xy else b""
  if xy==b"??":pair=("", "U")
  elif xy in conflicts:pair=("!", "")
  else:pair=tuple(chr(x) if x in b"MTADRC" else "" for x in xy)
  try:
   relative=Path(os.fsdecode(record[3:])).relative_to(scope)
  except ValueError:continue
  if not relative.parts:continue
  if len(relative.parts)==1 and not record.endswith(b"/"):
   marks[relative.name]=pair
   if renamed is not None and prior:
    before=Path(os.fsdecode(prior))
    if not before.is_absolute() and ".." not in before.parts:
     renamed[relative.name]=before
  elif descendants is not None:
   name=relative.parts[0]
   best=max(((code,slot) for slot,code in enumerate(pair)),
            key=lambda entry:gard_status_rank(*entry))
   if gard_status_rank(*best)>gard_status_rank(*descendants.get(name,("",0))):
    descendants[name]=best
 return marks

class UI:
 def __init__(self,mode,path):
  self.mode=mode;self.can_land=mode=="landing";self.path=path
  self.items=[];self.index=0;self.offset=0;self.option=0;self.help=False;self.notice=""
  self.closed=False;self.buf=b"";self.want=None;self.opened=None
  self.gard_marks={};self.gard_descendants={};self.gard_in_git=False
  self.want_reader=None
  self.gard_dialog=None
  self.gard_choice=0
  self.gard_name=""
  self.gard_replace=False
  self.gard_source=None
  self.gard_origin=None
  self.gard_error=""
  self.logo=None;self.header_logo=None;self.header_painted=False;self.preview=None;self.preview_key=None;self.pending=None;self.rendered=None;self.proc=None
  self.old_size=None;self.dirty=True;self.painted_img=None;self.force=True; self.text_cache=None
  self.last_click=None;self.text_path=None;self.text_lines=[];self.scroll=0
  self.renders=OrderedDict();self.render_bytes=0;self.enabled=[];self.credit_hit=None
  self.menu_hit=None;self.menu_return=None;self.settings_hit=None
  self.settings_index=0;self.settings_scroll=0;self.settings_toggles={};self.settings_rows={};self.home_help_scroll=0;self.home_help_max=0
  self.home_lang=home_language()
  if mode=="settings":self.read_settings()
  self.syntax=OrderedDict();self.syntax_job=None;self.syntax_key=None
  self.direct=mode=="open";self.text_stamp=None;self.next_text_poll=0;self.dir_cache=None
  self.document=None;self.horizontal=0;self.doc_width=0
  self.find_open=False;self.find_query="";self.find_row=None;self.find_pending=False;self.find_origin=0;self.find_pending=False
  if self.direct:
   self.mode="still" if path.suffix.lower() in STATIC_FORMATS else "text"
   self.text_path=path;self.path=path.parent
   if self.mode=="text":self.refresh_text()
  if GRAPHICS:
   for attr,source,limit in (("logo",LOGO,1024*1024),("header_logo",LOGO.with_name("logo-header.png"),65536)):
    try:
     with source.open("rb") as f: png=f.read(limit+1)
     if len(png)<=limit and png.startswith(b"\x89PNG\r\n\x1a\n"):setattr(self,attr,png)
    except OSError:pass
  if mode=="browser": self.load(path)
 def load(self,new,highlight=None):
  try: rows=list_level(new)
  except OSError:
   self.notice="این پوشه باز نشد";self.dirty=True;return
  self.gard_descendants={}
  self.gard_renamed={}
  worktree=[]
  self.gard_marks=gard_git_marks(new,self.gard_descendants,self.gard_renamed,worktree)
  self.gard_in_git=bool(worktree)
  names={name for name,_ in rows}
  gone=[(name,"-") for name,pair in self.gard_marks.items()
        if name not in names and "D" in pair]
  rows.extend(sorted(gone,key=lambda row:row[0].casefold()))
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
 def read_settings(self):
  self.notice=""
  self.settings_pending={}
  self.settings_stamp=khat_settings.fingerprint()
  try:self.settings_toggles=khat_settings.active()
  except (OSError,ValueError) as err:
   self.settings_toggles={};self.notice=str(err)
 def open_settings(self):
  self.mode="settings";self.help=False;self.settings_index=0;self.settings_scroll=0
  self.read_settings();self.force=True;self.dirty=True
 def toggle_setting(self):
  key=setting_keys()[self.settings_index]
  old=self.home_lang if key==HOME_LANG_KEY else self.settings_toggles.get(key)
  if old is None:return
  if key in self.settings_pending:self.settings_pending.pop(key)
  else:self.settings_pending[key]=("en" if old=="fa" else "fa") if key==HOME_LANG_KEY else ("off" if old=="on" else "on")
  self.notice="Unsaved changes" if self.settings_pending else ""
  self.dirty=True
 def apply_settings(self):
  if not self.settings_pending:return
  try:
   shell={key:value for key,value in self.settings_pending.items() if key!=HOME_LANG_KEY}
   if shell:
    self.settings_toggles=khat_settings.apply_preferences(shell)
    for key in shell:self.settings_pending.pop(key)
    self.settings_stamp=khat_settings.fingerprint()
   if HOME_LANG_KEY in self.settings_pending:
    value=self.settings_pending[HOME_LANG_KEY]
    save_home_language(value)
    self.home_lang=value
    self.settings_pending.pop(HOME_LANG_KEY)
   self.notice=khat_settings.saved_notice() if shell else "Home language saved"
  except (OSError,ValueError) as err:self.notice="Not saved: "+str(err)
  self.dirty=True
 def step(self,delta):
  if self.mode=="reader":
   self.reader_move(delta);return
  if self.mode=="settings":
   self.settings_index=max(0,min(self.settings_index+delta,len(setting_keys())-1));self.dirty=True;return
  if self.mode=="landing":
   self.option=(self.option+delta)%len(HOME_ACTIONS);self.dirty=True;return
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
   elif self.option==1:self.want=[RAW,"negar"]
   elif self.option==2:self.help=True;self.home_help_scroll=0
   elif self.option==3:self.open_settings()
   else:self.closed=True
   self.force=True;self.dirty=True;return
  if self.mode=="settings":self.toggle_setting();return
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
  self.find_open=False;self.find_query="";self.find_row=None;self.find_pending=False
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
  if self.mode!="settings":self.menu_return=self.mode
  self.mode="landing";self.help=False
  self.cancel();self.force=True;self.dirty=True
 def back(self):
  if self.help:self.help=False;self.force=True
  elif self.mode=="landing" and self.menu_return:
   self.mode=self.menu_return;self.menu_return=None;self.force=True
  elif self.mode in ("guide","settings"):
   self.mode="landing";self.force=True
  elif self.mode in ("text","still"):
   if self.direct:self.closed=True
   else:self.mode="browser";self.cancel_syntax();self.force=True
  elif self.mode=="browser" and self.can_land:
   self.mode="landing";self.cancel();self.force=True
  else:self.closed=True
  self.dirty=True
 def seek_text(self,direction=0):
  query=ud.normalize("NFC",self.find_query).casefold()
  count=self.text_count()
  if not query or not count:
   self.find_row=None;self.dirty=True;return
  first=self.find_origin if not direction else (self.find_row if self.find_row is not None else self.scroll)+direction
  sign=-1 if direction<0 else 1
  for i in range(count):
   index=(first+sign*i)%count
   if self.document is not None:
    role,text=self.document.row(index,lambda x:x,cells)
    if role=="border":continue
   else:text=self.text_lines[index]
   if query in ud.normalize("NFC",text).casefold():
    self.find_row=index
    self.scroll=min(index,max(0,count-max(1,self.old_size.lines-6)))
    self.dirty=True;return
  self.find_row=None;self.dirty=True

 def find_key(self,raw):
  k=normalized_key(raw)
  if k==b"\x1b":
   self.find_open=False;self.find_query="";self.find_row=None;self.find_pending=False;self.scroll=self.find_origin
  elif k in (b"\r",b"\n"):
   self.find_open=False
  elif k in (b"\x7f",b"\x08"):
   self.find_query=self.find_query[:-1];self.find_pending=True
  elif k in (b"\x03",b"\x11"):
   self.find_open=False;self.back()
  else:
   # The first CSI-u code point is the text key, not the physical shortcut.
   m=re.fullmatch(rb"\x1b\[(\d+)(?::[\d:]*)?(?:;(\d+)(?::([123]))?)?(?:;[\d:]+)?u",raw)
   if m:
    mods=(int(m[2] or 1)-1)&~(64|128)
    if mods not in (0,1) or m[3]==b"3":return
    try:char=chr(int(m[1]))
    except ValueError:return
   else:
    try:char=raw.decode()
    except UnicodeError:return
   if len(char)==1 and (not ud.category(char).startswith("C") or char in "\u200c\u200d") and len(self.find_query)<256:
    self.find_query+=char;self.find_pending=True
  self.dirty=True

 def gard_diff(self):
  if not self.items:return
  name,kind=self.items[self.index]
  staged,working=self.gard_marks.get(name,("",""))
  if kind=="dir" or name in (".","..") or (self.path/name).is_dir() or not (staged or working) or working=="U":
   self.notice="No tracked diff on this row";self.dirty=True;return
  # The selected file is data, never a Git option or a shell expression.
  args=["git","--no-pager","--literal-pathspecs","diff","--no-ext-diff","--no-textconv","--no-color"]
  label="Git diff · Worktree"
  if staged and not working and staged!="!":
   args.append("--cached");label="Git diff · Staged"
  paths=[name]
  before=self.gard_renamed.get(name)
  if before is not None and not working:
   try:
    root=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=self.path,stdout=subprocess.PIPE,
      stderr=subprocess.DEVNULL,timeout=.6,check=True)
    source=Path(os.fsdecode(root.stdout.removesuffix(b"\n")))/before
    paths.insert(0,os.path.relpath(source,self.path))
   except (OSError,ValueError,subprocess.SubprocessError):pass
  self.want_reader=(args+["--",*paths],self.path,label,False,True)
  self.want=[RAW,"khan"]

 def gard_begin(self,action):
  try:
   directory=gard_files.action_dir(self.path)
   self.gard_origin=(directory,gard_files.identity(directory))
   self.gard_source=None
   self.gard_name=""
   self.gard_replace=False
   if action in ("rename","trash"):
    name=self.items[self.index][0] if self.items else ""
    src=directory/gard_files.name_part(name)
    self.gard_source=(src,gard_files.identity(src))
    if action=="rename":
     self.gard_name=src.name;self.gard_replace=True
   self.gard_dialog=action;self.gard_error="";self.dirty=True
  except (OSError,ValueError):
   self.gard_dialog=None
   self.notice="Choose an existing file or folder (not .git or the parent)." if action in ("rename","trash") else "File actions are unavailable in this folder."
   self.dirty=True

 def gard_commit(self):
  action=self.gard_dialog
  try:
   directory,identity=self.gard_origin
   if gard_files.identity(directory)!=identity or gard_files.action_dir(self.path)!=directory:
    raise ValueError("This folder changed. Reopen the action.")
   if self.gard_source:
    src,identity=self.gard_source
    if gard_files.identity(src)!=identity:
     raise ValueError("This item changed. Select it again.")
   if action=="trash":
    gard_files.trash_item(src)
    name=None;notice=f"Moved to Trash: {src.name}"
   elif action=="rename":
    item=gard_files.rename_item(src,self.gard_name)
    name=item.name;notice=f"Renamed: {name}"
   else:
    item=gard_files.create(directory,self.gard_name,action=="folder")
    name=item.name;notice=f"Created: {name}"
   self.gard_dialog=None
   self.load(self.path,name)
   self.notice=notice
   if action=="file":self.want=[RAW,"negar",str(item)]
  except FileExistsError:
   self.gard_error="That name already exists; nothing was overwritten."
  except FileNotFoundError:
   self.gard_error="The item or folder no longer exists."
  except ValueError as err:
   self.gard_error=str(err)
  except OSError:
   self.gard_error="This action is not available here. Check permissions."
  self.dirty=True

 def gard_input(self,raw):
  k=normalized_key(raw)
  if not k:return
  if k in (b"\x1b",b"\x03",b"\x11"):
   self.gard_dialog=None;self.gard_error="";self.dirty=True;return
  number=gard_files.digit(k)
  if number is None:number=gard_files.digit(gard_files.text_key(raw).encode())
  if self.gard_dialog=="menu":
   if k in (b"\x1b[A",b"\x1b[B"):
    self.gard_choice=(self.gard_choice+(1 if k.endswith(b"B") else -1))%4
   elif number is not None or k in (b"\r",b"\n"):
    action=("file","folder","rename","trash")[self.gard_choice if number is None else number]
    self.gard_begin(action)
  elif self.gard_dialog=="trash":
   if number==0:self.gard_commit()
  elif k in (b"\r",b"\n"):
   self.gard_commit()
  elif k in (b"\x7f",b"\x08",b"\x15"):
   if k==b"\x15":self.gard_name=""
   else:
    end=len(self.gard_name)-1
    while end>0 and ud.category(self.gard_name[end]).startswith("M"):end-=1
    self.gard_name=self.gard_name[:max(0,end)]
   self.gard_replace=False;self.gard_error=""
  else:
   ch=gard_files.text_key(raw)
   if len(ch)==1 and gard_files.safe_char(ch) and ch!="/":
    new=("" if self.gard_replace else self.gard_name)+ch
    if len(os.fsencode(new))<=255:
     self.gard_name=new;self.gard_replace=False;self.gard_error=""
  self.dirty=True

 def handle(self,k):
  if self.mode=="text" and self.find_open:self.find_key(k);return
  if self.mode=="browser":
   if self.gard_dialog:self.gard_input(k);return
   if not self.help:
    action=gard_files.key(k,normalized_key(k))
    if action:
     if action=="menu":
      self.gard_dialog="menu";self.gard_choice=0;self.gard_error="";self.dirty=True
     elif action=="diff":self.gard_diff()
     return
  if self.mode=="landing":
   # Legacy terminals only send the translated character. Prefer explicit
   # physical Kitty keys when supplied; accept Persian/QWERTY text otherwise.
   k={"ق".encode():b"q",b"\x1b[1602u":b"q"}.get(k,k)
  k=normalized_key(reader_shortcut(k) if self.mode=="reader" else k)
  if not k:return
  rows=self.old_size.lines
  if self.mode=="reader":
   self.reader_key(k);return
  if self.mode=="landing" and k in ("ق".encode(),"ض".encode()):k=b"q"
  if k in (b"\x03",b"\x11",b"q"):
   if self.mode in ("text","still","guide") and k!=b"\x03":self.back()
   else:self.closed=True
   return
  if k in (b"?",b"\x1f"):
   self.help=not self.help;self.home_help_scroll=0;self.force=True;self.dirty=True;return
  if k==b"\x1b":self.back();return
  if (k==MENU_KEY or re.fullmatch(rb"\x1b\[92;5(?::1)?u",k)) and self.mode!="landing":self.go_home();return
  if self.mode=="landing" and k in (b"s",b"\x13"):
   self.open_settings();return
  if self.help and self.mode=="landing" and k==b"n":
   self.help=False;self.mode="guide";self.force=True;self.dirty=True;return
  if self.help and (self.mode=="landing" or self.mode=="browser" and self.gard_in_git):
   m=re.fullmatch(rb"\x1b\[<0;(\d+);(\d+)M",k)
   if k==MENU_KEY or (m and self.menu_hit and int(m[2])==self.menu_hit[0] and self.menu_hit[1]<=int(m[1])<=self.menu_hit[2]):
    if self.mode=="landing":self.back()
    else:self.go_home()
    return
   move={b"\x1b[A":-1,b"\x1b[B":1,b"\x1b[5~":-max(1,rows-5),b"\x1b[6~":max(1,rows-5),
         b"\x1b[H":-1000,b"\x1b[F":1000}
   mouse=re.fullmatch(rb"\x1b\[<(64|65);\d+;\d+M",k)
   amount=move.get(k,((-3 if mouse[1]==b"64" else 3) if mouse else 0))
   self.home_help_scroll=max(0,min(self.home_help_max,self.home_help_scroll+amount))
   self.dirty=True;return
  if self.help:return
  if self.mode=="settings" and k==b"\x13":self.apply_settings();return
  if self.mode=="settings" and k in (b" ",b"\r",b"\n"):self.toggle_setting();return
  if self.mode=="text" and k in (b"/",b"\x06"):
   self.find_open=True;self.find_query="";self.find_origin=self.scroll;self.find_row=None;self.dirty=True;return
  if self.mode=="text" and self.find_query and k in (b"n",b"N"):
   self.seek_text(1 if k==b"n" else -1);return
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
  if self.mode=="landing" and k==b"g":self.open_project();return
  if self.mode=="text" and k in (b"e",b"\x05"):
   if os.environ.get("KHAT_RESUME_EDITOR")=="1":self.closed=True
   else:
    self.want=[RAW,"negar",str(self.text_path)]
    if self.document is None and self.find_row is not None and self.find_query and self.find_row<len(self.text_lines):
     row=self.text_lines[self.find_row]
     needle=ud.normalize("NFC",self.find_query).casefold()
     # Map logical Unicode positions even when casefold expands a character.
     if len(row)<=8192:
      bounds={0:0}; units=[]; at=0; last=0
      for i,ch in enumerate(row):
       if i and not ud.combining(ch):
        unit=ud.normalize("NFC",row[last:i]).casefold();units.append(unit)
        at+=len(unit);bounds[at]=i;last=i
      unit=ud.normalize("NFC",row[last:]).casefold();units.append(unit);bounds[at+len(unit)]=len(row)
      base="".join(units); start=base.find(needle)
      while start>=0 and (start not in bounds or start+len(needle) not in bounds):
       start=base.find(needle,start+1)
      if start>=0:
       line=self.find_row+1; a,b=bounds[start],bounds[start+len(needle)]
       self.want=[RAW,"negar","--line",f"{line}:{a+1}",str(self.text_path)]
       self.nama_selection=(str(line),row,f"{a}:{b}")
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
  m=re.fullmatch(rb"\x1b\[<(\d+);(\d+);(\d+)([mM])",k)
  if not m or m[4]!=b"M":return
  button,x,y=(int(m[g]) for g in (1,2,3))
  if button in (64,65):self.step(-2 if button==64 else 2);return
  if button!=0:return
  if self.menu_hit:
   yy,x0,x1=self.menu_hit
   if y==yy and x0<=x<=x1:self.go_home();return
  if self.mode=="settings" and y in self.settings_rows:
   self.settings_index=self.settings_rows[y];self.toggle_setting();return
  if self.mode=="landing":
   if self.settings_hit and y==self.settings_hit[0] and self.settings_hit[1]<=x<=self.settings_hit[2]:
    self.open_settings();return
   if self.credit_hit:
    yy,x0,x1=self.credit_hit
    if y==yy and x0<=x<=x1:self.open_project();return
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
 def open_project(self):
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

 def reader_layout(self,details=False):
  """Keep parsed Git metadata available without leading with it."""
  selected=self.output[self.index] if getattr(self,"output",None) else None
  self.reader_details=details
  raw_prefixes=("index ","old mode ","new mode ","new file mode ","deleted file mode ",
   "similarity index ","dissimilarity index ","rename from ","rename to ",
   "copy from ","copy to ",r"\ No newline at end of file")
  self.output=[];self.reader_view_groups=[];self.reader_metadata={};self.reader_details_scroll=0
  grouped=self.reader_kind in ("grep","diagnostics","status")
  last_group=None
  counts=self.reader_group_counts
  for row in self.reader_rows:
   if row.kind=="branch":continue
   group=self.reader_row_group.get(id(row),0)
   if self.reader_kind=="diff" and (row.kind=="file" or (row.kind=="meta" and row.text.startswith("Binary files "))):
    self.reader_metadata.setdefault(group,[]).append(row.text)
   if self.reader_kind=="diff" and (row.kind=="path" or (
       row.kind=="meta" and row.text.startswith(raw_prefixes))):
    self.reader_metadata.setdefault(group,[]).append(row.text)
   else:
    if grouped and row.group and row.group!=last_group:
     self.output.append(Row("group",row.group,label=str(counts[row.group])))
     self.reader_view_groups.append(0)
    if grouped:last_group=row.group
    self.output.append(row);self.reader_view_groups.append(group)
  matches=[i for i,row in enumerate(self.output) if row is selected]
  self.index=matches[0] if matches else (next((i for i,row in enumerate(self.output) if row.kind in ("plus","match","diagnostic","status") and row.path),0))
  self.offset=min(self.offset,self.index);self.notice="";self.dirty=True

 def reader_move(self, delta):
  self.index=max(0,min(self.index+delta,len(self.output)-1))
  self.notice="";self.dirty=True

 def related_diff(self):
  if self.reader_kind=="pr":
   if self.reader_pr_url:
    self.want_reader=(["gh","pr","diff",self.reader_pr_url],Path.cwd(),"PR diff",True)
    self.want=[RAW,"khan"]
   return
  if not self.output or self.reader_root is None:return
  item=self.output[self.index]
  if self.reader_kind=="status" and item.kind=="status" and item.path and item.group in ("Staged","Unstaged"):
   args=["diff","--no-ext-diff","--no-textconv","--no-color"]
   if item.group=="Staged":args.append("--cached")
   name=Path(item.path)
   if name.is_absolute() or ".." in name.parts:return
   paths=[item.path]
   if item.label and set(item.label)&{"R","C"} and " → " in item.text:
    before=item.text.rsplit(" → ",1)[0]
    if not Path(before).is_absolute() and ".." not in Path(before).parts:paths.insert(0,before)
   args+=["--",*paths]
  elif self.reader_kind=="log" and item.kind=="commit":
   commit=item.expected or item.label or ""
   if not re.fullmatch(r"[a-f0-9]{7,64}",commit):return
   args=["show","--format=medium","--no-show-signature","--no-ext-diff","--no-textconv","--no-color","--diff-merges=first-parent",commit,"--"]
  else:
   self.notice="No tracked diff on this row";self.dirty=True;return
  # Only fixed local Git actions; the input label is never a command.
  self.want_reader=(["git","--no-pager","--literal-pathspecs",*args],self.reader_root,
                    "Git diff" if args[0]=="diff" else "Commit diff",False)
  self.want=[RAW,"khan"]

 def reader_key(self,k):
  if k==MENU_KEY:self.go_home();return
  rows=self.old_size.lines
  if k==b"\x1b" and self.reader_details and not self.help:
   self.reader_layout(False);return
  if k in (b"q",b"\x11",b"\x03",b"\x1b"):
   if self.help and k==b"\x1b":self.help=False;self.dirty=True
   else:self.closed=True
   return
  if k in (b"?",b"\x1f",b"\x1bOP",b"\x1b[11~"):self.help=not self.help;self.dirty=True;return
  if self.help:return
  if k==b"d" and (self.reader_kind in ("status","log") or self.reader_pr_url):
   self.related_diff();return
  if k in (b"m",b"\x1bOQ",b"\x1b[12~",b"\x1b[1Q",b"\x1b[57365u") and self.reader_kind in ("diff","log"):
   self.reader_layout(not self.reader_details);return
  if self.reader_details and k in (b"[",b"]"):
   self.reader_details_scroll=max(0,self.reader_details_scroll+(1 if k==b"]" else -1))
   self.dirty=True;return
  if k in (b"\x1b[A",b"\x1bOA",b"k"):self.reader_move(-1);return
  if k in (b"\x1b[B",b"\x1bOB",b"j"):self.reader_move(1);return
  if k in (b"\x1b[5~",b"\x1b[6~"):self.reader_move(max(1,rows-5)*(1 if k==b"\x1b[6~" else -1));return
  if k in (b"n",b"N") and self.reader_kind=="diff" and self.output:
   group=self.reader_view_groups[self.index]+(1 if k==b"n" else -1)
   section=[i for i,g in enumerate(self.reader_view_groups) if g==group] if 1<=group<=len(self.reader_sections) else []
   if section:
    target=next((i for i in section if self.output[i].kind=="plus"),next((i for i in section if self.output[i].kind=="minus"),section[0]))
    self.reader_details_scroll=0;self.reader_move(target-self.index)
   return
  if k in (b"\x1b[H",b"\x1b[F"):self.reader_move(len(self.output)*(1 if k.endswith(b"F") else -1));return
  if self.reader_kind=="paths" and k in (b"\x1b[C",b"\x1bOC"):k=b"\r"
  if k in (b"\x1b[D",b"\x1b[C"):
   self.horizontal=max(0,self.horizontal+(12 if k.endswith(b"C") else -12));self.dirty=True;return
  match=re.fullmatch(rb"\x1b\[<(\d+);(\d+);(\d+)M",k)
  if match:
   button,x,y=map(int,match.groups())
   if button in (64,65):self.reader_move(-3 if button==64 else 3);return
   if button==0 and self.menu_hit and y==self.menu_hit[0] and self.menu_hit[1]<=x<=self.menu_hit[2]:
    self.go_home();return
   start=self.reader_body_top
   if button==0 and start<=y<rows-1 and self.offset+y-start<len(self.output):
    self.reader_move(self.offset+y-start-self.index)
    k=b"\r"
  if k==b"\r" and not match and self.reader_kind=="log" and self.output and self.output[self.index].kind=="commit":
   self.reader_layout(not self.reader_details);return
  if k in (b"e",b"\x05",b"\r") and self.output:
   if self.reader_readonly:
    self.notice="Read-only diff";self.dirty=True;return
   item=self.output[self.index]
   dest=jump(item,self.reader_root)
   if not dest:
    self.notice="No editable file or folder on this row";self.dirty=True;return
   path,line=dest
   if path.is_dir():
    if k==b"\r" or self.reader_kind=="paths":self.want=[RAW,"gard",str(path)]
    else:self.notice="Press Enter to open this folder";self.dirty=True
    return
   if k==b"\r" and self.reader_kind!="paths":
    self.notice="Press e to edit this file";self.dirty=True;return
   position=(f"{line}:{item.column}" if item.kind=="diagnostic" and item.column else str(line))
   self.want=[RAW,"negar","--line",position,str(path)]
   expected=item.text if item.kind in ("plus","context") else item.expected
   if item.new and expected is not None and len(expected)<=8192:
    self.reader_selection=(str(line),expected)

 def reader_log_details(self,item):
  short=item.expected or item.label or ""
  if len(short)<7 or not re.fullmatch(r"[a-f0-9]{7,64}",short) or self.reader_root is None:
   return [f"Commit: {short}",f"Subject: {item.text}","No matching local commit."]
  cache=self.reader_log_cache
  if short not in cache:
   try:
    result=subprocess.run(["git","--no-pager","show","-s","--no-show-signature",
      "--format=%H%x00%an%x00%cn%x00%cI%x00%aI%x00%P%x00%B","--end-of-options",short+"^{commit}"],
      cwd=self.reader_root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
      check=True,timeout=.35)
    lines=commit_detail_lines(result.stdout[:32768])
   except (OSError,subprocess.SubprocessError):lines=[]
   cache[short]=lines or [f"Commit: {short}",f"Subject: {item.text}","No matching local commit."]
   if len(cache)>32:cache.popitem(last=False)
  return cache[short]

 def draw_reader(self, put, band, ribbon, clear, fill_to_edge):
  c,r=self.old_size.columns,self.old_size.lines
  for y in range(1,r+1):clear(y)
  title={"diff":"Git diff","grep":"Search results","paths":"Files and folders","text":"Command output",
         "diagnostics":"Build diagnostics","log":"Git history","status":"Git status","pr":"Pull request","stat":"Diff summary"}[self.reader_kind]
  query,filters=search_fields(self.reader_command) if self.reader_kind=="grep" else ("","")
  trail=((title+"  /  "+query) if query else title) if self.reader_kind=="grep" else (self.reader_command or title)
  band(1,"Khat Khan",visual(trail),menu=True)
  if self.help:
   for y,t in enumerate(("↑ ↓ / Page Up & Down  •  بالا و پایین","← →  •  پیمایش افقی",
      "n / Shift+N  ·  Next / previous file in long diffs","m / F2  ·  Toggle Git details; [ / ] scroll the box",
      "Status / Log / PR: d  ·  Open the related diff; q returns",
      "Find: Enter / → / e  ·  Open a folder in Khat Gard or edit a file in Khat Negar",
      "e  ·  Edit selected source line in Khat Negar",
      "Esc / ?  ·  Close help"),4):
    if y<r-2:put(y,4,visual(t),MUTED)
   ribbon((("Esc","Back"),("Ctrl+Q","Quit")));return
  if not self.output and self.reader_kind!="status":
   empty={
    "diff":("No changes","No diff lines were sent to Khat Khan."),
    "status":("No worktree changes","Nothing staged, unstaged, or untracked."),
    "grep":("No matches","Try a different query or loosen its filters."),
    "paths":("No paths found","Try a different folder or filter."),
    "log":("No commits to show","This history query returned nothing."),
    "pr":("No pull request output","Check the command in your terminal."),
    "diagnostics":("No diagnostics to show","The command didn't send any messages here."),
    "text":("No output","Nothing was sent to Khat Khan."),
    "stat":("No changes","No file counts were sent to Khat Khan."),
   }
   label,hint=empty[self.reader_kind]
   middle=max(4,(r-2)//2)
   put(middle,max(2,(c-cells(label))//2+1),label,MINT+";1")
   hint=cut(hint,c-4)
   put(middle+1,max(2,(c-cells(hint))//2+1),hint,MUTED)
   self.reader_body_top=r-1
   ribbon(((MENU_LABEL,"Home"),("? / F1","Help"),("Ctrl+Q","Quit")))
   return
  diff=self.reader_kind=="diff"
  column=self.reader_numbers
  pinned=self.reader_view_groups[self.index] if diff and self.output else 0
  detail_id=(self.output[self.index].label if self.reader_kind=="log" and self.output else pinned)
  if detail_id!=getattr(self,"reader_pinned",None):
   self.reader_pinned=detail_id;self.reader_details_scroll=0
  if diff:
   section=self.reader_sections[pinned-1] if pinned else None
   label=(section[0].label or section[0].text.removeprefix("diff --git ")) if section else "Changes"
   if len(self.reader_sections)>1 and pinned:
    total_files,total_add,total_remove=self.reader_totals
    more=f"{pinned}/{total_files} files  ·  total +{total_add} −{total_remove}" if c>=100 else f"{pinned}/{total_files}"
   else:more=""
   adds,removes=(section[1],section[2]) if section else self.reader_totals[1:]
   surface=PICK
   fill_to_edge(2,1,surface)
   gap="   " if c>=65 else " "
   more=more if c>=48 else ""
   counts=f" +{adds}{gap}−{removes} "
   ax=max(3,c-cells(counts)+1)
   right=ax-cells(more)-2 if more else ax
   width=max(1,right-4)
   put(2,3,visual(compact_label(label,width,"/")),surface+";"+MINT+";1",width)
   if more:put(2,right,more,surface+";"+MUTED,cells(more))
   put(2,ax,f" +{adds}",surface+";"+MINT+";1")
   put(2,ax+cells(f" +{adds}{gap}"),f"−{removes} ",surface+";"+VIOLET+";1")
  start=4
  if self.reader_kind=="grep" and filters and r>=16:start=5
  if diff and self.reader_details:
   section=self.reader_sections[pinned-1] if pinned else None
   meta=list(self.reader_metadata.get(pinned,()))
   text=" ".join(meta)
   before=next((x[4:] for x in meta if x.startswith("--- ")),None)
   after=next((x[4:] for x in meta if x.startswith("+++ ")),None)
   kind=("Added" if "new file mode" in text or before=="/dev/null" else
     "Deleted" if "deleted file mode" in text or after=="/dev/null" else
     "Renamed" if any(x.startswith("rename from ") for x in meta) else
     "Copied" if any(x.startswith("copy from ") for x in meta) else
     "Binary" if any(x.startswith("Binary files ") for x in meta) else "Modified")
   stat=(f"  ·  +{section[1]} / −{section[2]}" if section else "")
   hunks=self.reader_hunks.get(pinned,0)
   summary=kind+stat+f"  ·  {hunks} {'hunk' if hunks==1 else 'hunks'}"
   extra=[]
   if kind in ("Renamed","Copied") and before and after:extra.append(f"{before} → {after}")
   elif kind in ("Renamed","Copied"):extra.extend(x for x in meta if x.startswith(("rename ","copy ")))
   commit=self.reader_commit_info
   for key in ("subject","commit","author","date"):
    if commit.get(key):extra.append(f"{key.title()}: {commit[key]}")
   # Raw paths and object IDs remain available within the same box.
   display=[summary]+extra+meta
  elif self.reader_kind=="log" and self.reader_details:
   focus=self.output[self.index] if self.output else None
   display=self.reader_log_details(focus) if focus and focus.kind=="commit" else ["Select a commit row."]
  if self.reader_kind in ("diff","log") and self.reader_details:
   cap=max(1,min(4,(r-10)//2))
   skip=min(self.reader_details_scroll,max(0,len(display)-cap))
   self.reader_details_scroll=skip
   x=2; span=c-2
   title="╭─ Git details"
   count=f" {skip+1}–{min(skip+cap,len(display))}/{len(display)} " if len(display)>cap else " "
   put(3,x,title+"─"*max(0,span-cells(title)-cells(count)-1)+count+"╮",VIOLET,span)
   for i in range(cap):
    entry=display[skip+i] if skip+i<len(display) else ""
    body="│ "+cut(visual(entry),span-4)
    accent=("38;2;122;77;0" if BAR.startswith("48;2;204") else "38;2;249;226;175") if entry.startswith("Commit:") else (MINT if skip+i==0 else MUTED)
    put(4+i,x,body+" "*max(0,span-1-cells(body))+"│",BAR+";"+accent,span)
   put(4+cap,x,"╰"+"─"*(span-2)+"╯",VIOLET,span)
   start=(6 if diff else 5)+cap
  if diff:
   put(start-1,2,f"{'Old':>{column}} {'New':>{column}} │",MUTED)
   put(start-1,2*column+7,self.notice or ("Read-only diff" if self.reader_readonly else "Changes"),MUTED)
  else:
   mb=self.reader_kind
   tallies=self.reader_stats
   if mb=="grep":
    matches=tallies.get("match",0); files=len(self.reader_group_counts)
    info=f"{matches} {'match' if matches==1 else 'matches'} in {files} {'file' if files==1 else 'files'}"
   elif mb=="diagnostics":
    errors=tallies.get("error",0);warnings=tallies.get("warning",0)
    info=f"{errors} {'error' if errors==1 else 'errors'} · {warnings} {'warning' if warnings==1 else 'warnings'}"
    if not (tallies.get("error") or tallies.get("warning")):info="Build output"
   elif mb=="log":
    commits=tallies.get("commit",0);info=f"{commits} {'commit' if commits==1 else 'commits'}"
   elif mb=="status":
    names={"Conflict":"conflicts","Staged":"staged","Unstaged":"unstaged",
           "Untracked":"untracked","Ignored":"ignored"}
    info="  ·  ".join(f"{self.reader_group_counts[g]} {names[g]}" for g in names if g in self.reader_group_counts)
    info=info or "No worktree changes"
    if self.reader_rebasing:info="Rebase in progress  ·  "+info
   elif mb=="pr":info="Pull request overview"
   elif mb=="stat":info="Changes by file"
   elif mb=="paths":info=f"{len(self.output)} {'path' if len(self.output)==1 else 'paths'}"
   else:info=f"{len(self.output)} lines"
   fill_to_edge(2,1,PICK)
   put(2,3,info if self.output or mb=="status" else "No output",PICK+";"+MINT+";1")
   if mb=="grep":
    if self.notice:put(3,3,self.notice,MUTED)
    elif self.reader_command:put(3,3,visual(self.reader_command),MUTED)
    else:put(3,3,"e  Open source",MUTED)
    if start==5:put(4,3,visual(filters),VIOLET)
   elif start==4:
    if self.notice:put(3,3,self.notice,MUTED)
    elif mb=="status":
     branch=next((x.text for x in self.reader_rows if x.kind=="branch"),"")
     put(3,3,visual(branch or "e  Open source"),MUTED,c-5)
    elif mb=="diagnostics":put(3,3,"e  Open source",MUTED)
    elif mb=="paths":put(3,3,"Open a folder or edit a file",MUTED)
    elif mb=="log":put(3,3,"m  Commit details",MUTED)

  self.reader_body_top=start
  view=max(1,r-start-1)
  last_offset=max(0,len(self.output)-view)
  self.offset=max(0,min(self.offset,self.index,last_offset))
  if self.index>=self.offset+view:self.offset=min(last_offset,self.index-view+1)
  progress=100 if not last_offset else min(100,self.offset*100//last_offset)
  light=BAR.startswith("48;2;204")
  search_hit="38;2;122;77;0" if light else "38;2;249;226;175"
  minus="48;2;248;219;226" if light else "48;2;62;36;52"
  plus="48;2;223;239;213" if light else "48;2;35;57;48"
  strong={"minus":"48;2;244;169;184" if light else "48;2;104;49;69",
          "plus":"48;2;182;222;156" if light else "48;2;57;96;70"}
  for y,item in enumerate(self.output[self.offset:self.offset+view],start):
   idx=y-start+self.offset
   selected=idx==self.index
   marker={"minus":"−","plus":"+","context":" "}.get(item.kind," ")
   bg={"minus":minus,"plus":plus}.get(item.kind,PICK if selected else "")
   fg={"file":MINT,"path":MINT,"hunk":VIOLET,"meta":MUTED}.get(item.kind,BAR_FG)
   pointer="›" if selected else " "
   put(y,1,pointer,VIOLET+";1" if selected else MUTED,1)
   if bg:fill_to_edge(y,2,bg)
   gutter=f"{str(item.old or ''):>{column}} {str(item.new or ''):>{column}} │{marker} " if diff else ""
   if gutter:
    gutter_style=MUTED+(";" +bg if bg else "")
    put(y,2,gutter,gutter_style,len(gutter))
    if item.kind in ("plus","minus"):
     put(y,2*column+5,marker,fg+";"+bg+";1",1)
   x=2+len(gutter);width=c-x+1
   if width<1:continue
   display=item.label if item.label is not None else item.text
   if not diff and item.kind=="group":
    title="  "+visual(item.text)+("  ·  "+item.label if item.label else "")
    fill_to_edge(y,2,PICK)
    put(y,2,title,PICK+";"+VIOLET+";1",width);continue
   if not diff and item.kind in ("pr-title","pr-review","pr-field"):
    heading=item.label or ""
    put(y,3,visual(heading),";".join(filter(None,(VIOLET if item.kind=="pr-title" else MUTED,bg))),16)
    x=21
    if item.kind=="pr-title":fg=MINT+";1"
    if item.kind=="pr-review":
     fg={"APPROVED":MINT,"CHANGES REQUESTED":"38;2;243;139;168" if not light else "38;2;151;23;53"}.get(item.text,search_hit)
    if heading=="Added":fg=MINT
    if heading=="Removed":fg="38;2;243;139;168" if not light else "38;2;151;23;53"
    put(y,x,visual(item.text),";".join(filter(None,(fg,bg))),c-x)
    continue
   if item.kind=="stat-file":
    value=item.label or ""
    x=max(4,c-cells(value)-2)
    put(y,3,visual(compact_label(item.text,x-4,"/")),MINT,x-4)
    put(y,x,value,VIOLET);continue
   if item.kind=="pr-check":
    status=item.label or ""
    hue={"PASSED":MINT,"FAILED":"38;2;243;139;168","PENDING":search_hit}.get(status,MUTED)
    put(y,3,status,hue+";1");put(y,15,visual(item.text),MUTED,c-15);continue
   if not diff and item.kind in ("match","diagnostic","status","commit"):
    display=item.text
    if item.kind in ("match","diagnostic"):
     place=str(item.new or "")
     if item.kind=="diagnostic" and item.column:place+=f":{item.column}"
     gutter_width=max(7,min(13,len(place)+2))
     put(y,2,place.rjust(gutter_width-1)+" │ ",MUTED+(";" +bg if bg else ""),gutter_width+2)
     x=gutter_width+4
     if item.kind=="diagnostic":
      badge=(item.severity or "note").upper()
      hue={"error":"38;2;243;139;168","warning":"38;2;249;226;175"}.get(item.severity,MINT)
      badge=badge.ljust(8)
      put(y,x,badge,hue+(";" +bg if bg else "")+";1")
      x+=cells(badge)+1
    elif item.kind=="status":
     raw=item.label or "  "
     code=(raw[1] if item.group=="Unstaged" and len(raw)>1 else raw[:1])
     if item.group=="Untracked":code="U"
     elif item.group in ("Conflict","Ignored"):code=raw
     red="38;2;151;23;53" if light else "38;2;243;139;168"
     tint={"Staged":"38;2;15;99;82" if light else MINT,
           "Unstaged":search_hit,"Untracked":MUTED,
           "Conflict":red,"Ignored":MUTED}.get(item.group,MUTED)
     if code in ("D","DD"):tint=red
     put(y,4,code,tint+(";" +bg if bg else "")+";1",2);x=9
     fg=tint
    else:
     graph=item.group or ""
     put(y,3,graph,VIOLET+(";" +bg if bg else ""))
     x=3+cells(graph)
     put(y,x,item.label or "",search_hit+(";" +bg if bg else "")+";1")
     x+=cells(item.label or "")+2
     for ref in item.refs:
      if cells(ref)+x+15>=c:break
      text="["+ref+"]"
      hue=MINT if ref.startswith("HEAD") else VIOLET if ref.startswith("tag:") else MUTED
      put(y,x,visual(text),hue+(";" +bg if bg else "")+";1")
      x+=cells(text)+1
    width=c-x+1
    if width<1:continue

   if diff and item.kind=="file":
    shown=visual(compact_label(display,max(0,width-6),"/"))
    put(y,x,"── "+shown+" ",VIOLET+";1",width)
    stop=min(width,cells(shown)+4)
    if stop<width:put(y,x+stop,"─"*(width-stop),MUTED+";2",width-stop)
    continue
   if diff and item.kind=="hunk":
    m=re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: (.*))?$",item.text)
    if m:
     hunk_start=int(m[3]);count=int(m[4] or 1)
     display=f"Lines {hunk_start}–{hunk_start+count-1}" if count>1 else (f"Line {hunk_start}" if count else f"After line {hunk_start}")
     if m[5]:display+="  ·  "+m[5]
     put(y,x,visual(display),MUTED+";2",width)
     continue
   logical=display[:8192]
   line=safe(logical.replace("\t","  ")) + ("…" if len(display)>len(logical) else "")
   # Carry word styles with their original offsets when reordering Persian.
   spans=[(a+item.text[:a].count("\t"),
           b+item.text[:b].count("\t")) for a,b in item.marks]
   syntax=syntax_style(line,item.kind)
   mixed=NATIVE_BIDI and any(ud.bidirectional(ch) in ("R","AL") for ch in line)
   if mixed:
    put(y,x,slice_cells(line,self.horizontal,width),";".join(filter(None,(fg,bg))),width)
    continue
   groups=[];pos=0
   for i,glyph in _visual(line,True):
    if not glyph:continue
    hit=any(a<=i<b for a,b in spans)
    status_bg=strong.get(item.kind,bg) if hit else bg
    tone=next((color for a,b,color in syntax if a<=i<b),None)
    tone_color=(search_hit+";1;4" if hit and item.kind=="match" else {"mint":MINT,"violet":VIOLET,"muted":MUTED}.get(tone,fg))
    style=";".join(filter(None,(tone_color,status_bg)))
    if groups and groups[-1][2]==style:groups[-1][1]+=glyph
    else:groups.append([pos,glyph,style])
    pos+=cells(glyph)
   for part_start,part,style in groups:
    right=self.horizontal+width
    if part_start>=right:break
    pos=max(0,part_start-self.horizontal)
    visible=slice_cells(part,max(0,self.horizontal-part_start),max(0,right-max(part_start,self.horizontal)))
    if visible:put(y,x+pos,visible,style,width-pos)
  actions=[("↑ ↓","Scroll")]
  if self.reader_root is not None and self.reader_kind not in ("text","log","paths","pr","stat"):actions.append(("e","Edit"))
  if self.reader_kind in ("diff","log"):
   actions.append(("m / F2","Hide details" if self.reader_details else "Git details"))
  if self.reader_kind in ("status","log") or self.reader_pr_url:actions.append(("d","Diff"))
  if self.reader_kind=="paths":actions.append(("Enter / → / e","Open"))
  ribbon(actions+[(MENU_LABEL,"Home"),("? / F1","Help"),("Ctrl+Q","Quit")],status=f"{progress}%")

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
  def fill_to_edge(y,x,style):
   nonlocal s
   s+=f"{CSI}{y};{x}H{CSI}{style}m{CSI}0K{CSI}0m"
  def center(y,t,style=""):
   t=visual(t);put(y,max(1,(c-cells(t))//2+1),t,style)
  header_image=None
  def band(y,label,trail="",menu=False,separator=None):
   nonlocal header_image
   put(y,1," "*max(1,c-1),BAR+";"+BAR_FG)
   start=2
   if menu:
    if self.header_logo:
     header_image=(self.header_logo,HEADERID,start,y,3,1)
    else:put(y,start+1,"◆",BAR+";"+VIOLET,1)
    put(y,start+4,"Home",BAR+";"+MUTED,4)
    self.menu_hit=(y,start,start+7)
    put(y,start+9,"/",BAR+";"+MUTED,1)
    start+=11
   put(y,start,label,BAR+";"+MINT+";1",max(1,c-start))
   start+=cells(label)+3
   if trail:
    room=c-start-1
    if room>=(6 if separator else 10):
     if separator:trail=compact_label(trail,room,separator)
     elif cells(trail)>room:
      keep=[]
      for ch in reversed(trail):
       if cells("".join(keep))+cells(ch)>=room:break
       keep.append(ch)
      trail="…"+"".join(reversed(keep))
     put(y,max(start,c-cells(trail)-1),trail,BAR+";"+BAR_FG,room)
  def ribbon(pairs,status=""):
   gap="  │  "
   labels=[(k,l) for k,l in pairs]
   size=lambda:sum(cells(k)+bool(k and l)+cells(l) for k,l in labels)+cells(gap)*max(0,len(labels)-1)
   usable=c-(cells(status)+4 if status else 0)
   if size()>usable-4:gap=" · "
   if self.mode=="reader" and size()>usable-4:
    # Preserve Quit in small panes; shorten key aliases and remove
    # secondary hints before clipping any executable key.
    labels=[(k.split(" / ")[0],l if k=="Ctrl+Q" else "") for k,l in labels]
    for optional in (MENU_LABEL,"↑ ↓","?"):
     if size()>usable-2:labels=[pair for pair in labels if pair[0]!=optional]
   if size()>usable-2:labels=[(k,"") for k,_ in labels]
   put(r-1,1," "*max(1,c-1),BAR+";"+BAR_FG)
   if status:put(r-1,c-cells(status)-1,status,BAR+";"+MUTED)
   x=max(2,(usable-size())//2+1)
   for i,(k,l) in enumerate(labels):
    if i:put(r-1,x,gap,BAR+";"+MUTED);x+=cells(gap)
    if k:put(r-1,x,k,BAR+";"+MINT+";1");x+=cells(k)
    if k and l:x+=1
    if l:
     shown=visual(l);put(r-1,x,shown,BAR+";"+BAR_FG);x+=cells(shown)
  def crumb(path):
   try: path=Path("~")/path.relative_to(HOME)
   except ValueError: pass
   return " › ".join(visual(x) for x in path.parts)
  image=None
  self.credit_hit=None;self.menu_hit=None;self.settings_hit=None
  quit_label="Back" if RETURN_MENU else "Quit"
  def flush_header():
   nonlocal s
   if GRAPHICS and (header_image or self.header_painted):
    s+=deletion(HEADERID)
    if header_image:s+=kitten(*header_image)
    self.header_painted=bool(header_image)
  if self.mode=="reader":
   self.draw_reader(put, band, ribbon, row, fill_to_edge);flush_header()
   send(f"{CSI}?2026h"+s+f"{CSI}?2026l" if KITTY_KEYS else s);return
  if self.help and self.mode=="landing":
   for y in range(1,r+1):row(y)
   band(1,"Help",menu=True)
   w=min(66,c-4);x=max(2,(c-w)//2+1);entries=[]
   def box(title,items,separators=False):
    entries.append(("head",title,""))
    for i,(label,text,*commands) in enumerate(items):
     if i and separators:entries.append(("rule","",""))
     entries.append(("line",label,text))
     entries.extend(("command",command,"") for command in commands)
    entries.append(("end","",""))
   if self.home_lang=="en":
    box("Home shortcuts",(("↑ / ↓","Select a row"),("Enter","Open the selected row"),
        ("1 / 2","Files / Editor"),("? / F1","Help"),("s / q","Settings / Quit"),("n","Khat Nama guide")))
    entries.append(("gap","",""))
    box("Commands",(("Khat Gard","Browse files and folders","khat gard [DIR]"),
        ("Khat Negar","Edit a file","khat negar [FILE]"),
        ("Khat Nama","Read a file with rich formatting","khat nama FILE"),
        ("Khat Khan","Read command output","git diff | khat khan"),
        ("Settings","Change local preferences","khat settings","khat settings --inline")),True)
    entries.extend((("plain","khat --help  ·  All commands and examples",""),("gap","","")))
    box("RTL Support and Recommended Setup",(("","Khat supports Persian and mixed-direction text."),
         ("","Ghostty is optional; recommended for image previews."),
         ("macOS","brew install --cask ghostty")))
   else:
    box("میانبرهای خانه",(("↑ / ↓","انتخاب گزینه"),("Enter","باز کردن گزینهٔ انتخاب‌شده"),
        ("1 / 2","خط گرد / خط نگار"),("? / F1","راهنما"),("s / q","تنظیمات / خروج"),("n","راهنمای خط نما")))
    entries.append(("gap","",""))
    box("دستورها",(("Khat Gard","مرور فایل‌ها و پوشه‌ها","khat gard [DIR]"),
        ("Khat Negar","ویرایش فایل","khat negar [FILE]"),
        ("Khat Nama","خواندن فایل با قالب‌بندی غنی","khat nama FILE"),
        ("Khat Khan","خواندن راحت‌تر خروجی دستور","git diff | khat khan"),
        ("Settings","تغییر تنظیمات خط","khat settings","khat settings --inline")),True)
    entries.extend((("plain","برای دستورها و نمونه‌ها: khat --help",""),("gap","","")))
    box("راست‌به‌چپ و ترمینال پیشنهادی",(("","خط از فارسی و متن دوزبانه پشتیبانی می‌کند."),
         ("","گوستی برای پیش‌نمایش تصویر پیشنهاد می‌شود."),
         ("macOS","brew install --cask ghostty")))
   # Width-aware single-column help keeps commands visible in a narrow tab.
   if w<54:
    import textwrap
    wrapped=[]
    for role,label,value in entries:
     if role=="line":
      if label:wrapped.append((role,label,""))
      wrapped.extend((role,"",fragment) for fragment in textwrap.wrap(value,max(10,w-5)))
     else:wrapped.append((role,label,value))
    entries=wrapped
   capacity=max(1,r-4)
   self.home_help_max=max(0,len(entries)-capacity)
   self.home_help_scroll=min(self.home_help_scroll,self.home_help_max)
   for y,(role,label,value) in enumerate(entries[self.home_help_scroll:self.home_help_scroll+capacity],3):
    if role=="head":
     title=cut("╭─ "+visual(label)+" ",w-1)
     put(y,x,title+"─"*max(0,w-cells(title)-1)+"╮",VIOLET,w)
    elif role=="end":put(y,x,"╰"+"─"*(w-2)+"╯",VIOLET,w)
    elif role=="rule":put(y,x,"│"+"─"*(w-2)+"│",VIOLET+";2",w)
    elif role=="plain":center(y,label,MUTED)
    elif role=="command":
     put(y,x,"│"+" "*(w-2)+"│",VIOLET,w)
     put(y,x+2,"> "+label,MINT,max(1,w-3))
    elif role=="line":
     put(y,x,"│"+" "*(w-2)+"│",VIOLET,w)
     if label:put(y,x+2,label,MINT,13)
     offset=15 if label else 2
     if value:put(y,x+offset,visual(value),BAR_FG,max(1,w-offset-1))
   hints=[("Esc / F1","Close help"),(MENU_LABEL,"Home"),("Ctrl+Q",quit_label)]
   if self.home_help_max:hints.insert(0,("↑ ↓","Scroll"))
   ribbon(hints,status=f"{self.home_help_scroll*100//self.home_help_max}%" if self.home_help_max else "")
  elif self.help:
   for y in range(1,r+1):row(y)
   name={"landing":"Khat Home","settings":"Settings","text":"Khat Nama","still":"Khat Nama","browser":"Khat Gard","guide":"Khat Nama"}[self.mode]
   trail=crumb(self.text_path if self.mode=="text" else self.path) if self.mode!="landing" else ""
   band(1,name,trail,menu=self.mode!="landing")
   accent=VIOLET if self.mode=="landing" else MINT
   lines=(("↑ ↓","انتخاب گزینه"),("Space / Enter","تغییر وضعیت"),("Esc","برگشت به خانه")) if self.mode=="settings" else (("Esc","برگشت به خانه"),("g","رفتن به خط گرد")) if self.mode=="guide" else (("Esc","بازگشت"),("o / Ctrl+O","باز کردن با برنامهٔ سیستم")) if self.mode=="still" else (
    (("↑ ↓", "بالا و پایین رفتن"),("e / Ctrl+E", "ویرایش فایل اصلی"),("o / Ctrl+O", "باز کردن با برنامهٔ سیستم"),("Esc", "بازگشت"),(MENU_LABEL,"باز کردن منوی اصلی"))
    if self.mode=="text" else
    (("↑ ↓", "جابه‌جایی بین موارد قابل باز کردن"),("Enter", "باز کردن فایل یا ورود به پوشه"),("Backspace", "بازگشت به پوشهٔ بالایی"),(MENU_LABEL,"باز کردن منوی اصلی"),("Esc", "برگشت به صفحهٔ قبل"))
   )
   if self.mode=="text" and self.document is not None:lines=lines[:1]+(("← →","پیمایش افقی جدول"),)+lines[1:]
   if self.mode=="browser":lines=lines[:2]+(("a","منوی عملیات فایل"),("d","دیدن دیف فایل انتخاب‌شده"))+lines[2:]
   if self.mode=="browser" and self.gard_in_git:
    w=min(64,c-4);x=max(2,(c-w)//2+1)
    entries=[]
    def label_box(title,items):
     entries.append(("head",title,"",""))
     entries.extend(items)
     entries.append(("end","","",""))
    label_box("Khat Gard Help", [("shortcut",k,l,MINT) for k,l in lines])
    entries.append(("gap","","",""))
    label_box("Git status guide",[
      ("pair","S","Staged: in the next commit",BAR_FG),
      ("pair","W","Worktree: not staged yet",BAR_FG),
      ("divider","","",""),
      ("badge","A","Added",gard_status_color("A",0)),
      ("badge","M","Modified",gard_status_color("M",1)),
      ("badge","D","Deleted",gard_status_color("D",1)),
      ("badge","R","Renamed",gard_status_color("R",0)),
      ("badge","C","Copied",gard_status_color("C",0)),
      ("badge","T","Type changed",gard_status_color("T",1)),
      ("badge","U","Untracked",gard_status_color("U",1)),
      ("badge","!","Conflict",gard_status_color("!",0)),
      ("caption","","Color can depend on S or W.",MUTED),
      ("divider","","",""),
      ("caption","","Changes inside this folder",BAR_FG),
      ("color","Mint","staged changes",gard_status_color("M",0)),
      ("color","Yellow","unstaged changes",gard_status_color("M",1)),
      ("color","Red","deletion or conflict",gard_status_color("D",1)),
      ("color","Gray","untracked",gard_status_color("U",1)),
    ])
    height=max(1,r-4)
    self.home_help_max=max(0,len(entries)-height)
    self.home_help_scroll=min(self.home_help_scroll,self.home_help_max)
    for yy,(role,k,l,style) in enumerate(entries[self.home_help_scroll:self.home_help_scroll+height],3):
     if role=="head":
      title=cut("╭─ "+k+" ",w-1)
      put(yy,x,title+"─"*max(0,w-cells(title)-1)+"╮",accent,w)
     elif role=="end":put(yy,x,"╰"+"─"*(w-2)+"╯",accent,w)
     elif role=="divider":put(yy,x,"│"+"─"*(w-2)+"│",accent+";2",w)
     elif role!="gap":
      put(yy,x,"│"+" "*(w-2)+"│",accent,w)
      if role=="shortcut":
       put(yy,x+2,k,style+";1",10)
       rtl=visual(l);put(yy,max(x+12,x+w-cells(rtl)-2),rtl,BAR_FG,max(1,w-14))
      elif role in ("pair","badge"):
       put(yy,x+2,k,style+";1",1);put(yy,x+5,l,style if role=="badge" else BAR_FG,w-6)
      elif role=="color":
       put(yy,x+2,"●",style+";1",1)
       put(yy,x+5,k,style+";1",cells(k))
       start=x+5+cells(k)
       put(yy,start,": "+l,BAR_FG,max(1,x+w-1-start))
      else:put(yy,x+2,l,style,w-3)
    hints=[("Esc / F1","Close help"),("Ctrl+Q",quit_label)]
    if self.home_help_max:hints.insert(0,("↑ ↓","Scroll"))
    ribbon(hints,status=f"{self.home_help_scroll*100//self.home_help_max}%" if self.home_help_max else "")
    flush_header()
    send(f"{CSI}?2026h"+s+f"{CSI}?2026l" if KITTY_KEYS else s);return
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
   ribbon((("Esc / F1","Close help"),("Ctrl+Q",quit_label)))
  elif self.mode=="settings":
   for y in range(1,r+1):row(y)
   band(1,"Settings",menu=True)
   entries=khat_settings.preference_entries();keys=setting_keys()
   names=khat_settings.PREFERENCE_LABELS
   chosen=next((i for i,f in enumerate(entries) if f==("item",keys[self.settings_index])),0)
   h=max(1,r-6);max_scroll=max(0,len(entries)-h)
   self.settings_scroll=min(max_scroll,max(0,min(self.settings_scroll,chosen)))
   if chosen>=self.settings_scroll+h:self.settings_scroll=min(max_scroll,chosen-h+1)
   w=min(79,c-4);x=max(2,(c-w)//2+1);self.settings_rows={}
   put(2,x,"Interactive Zsh only · pipes and redirects stay unchanged",MUTED,w)
   for y,(kind,value) in enumerate(entries[self.settings_scroll:self.settings_scroll+h],4):
    if kind=="head":
     title=cut("╭─ "+value+" ",w-1)
     put(y,x,title+"─"*max(0,w-cells(title)-1)+"╮",VIOLET,w)
    elif kind=="tail":put(y,x,"╰"+"─"*(w-2)+"╯",VIOLET,w)
    elif kind in ("note","sub"):
     put(y,x,"│"+" "*(w-2)+"│",VIOLET,w)
     put(y,x+3,value,VIOLET+";1" if kind=="sub" else MUTED,w-6)
    else:
     idx=keys.index(value)
     changes=self.settings_pending
     state=changes.get(value,self.home_lang if value==HOME_LANG_KEY else self.settings_toggles.get(value,"—"))
     sel=idx==self.settings_index
     put(y,x,"│"+" "*(w-2)+"│",PICK+";"+VIOLET if sel else VIOLET,w)
     fg=MINT if sel else BAR_FG
     prefix=("› " if sel else "  ")+names[value]
     put(y,x+2,prefix,fg,w-12)
     if value==HOME_LANG_KEY:
      column=x+2+cells(prefix)+3
      if column+cells("زبان خانه")<x+w-11:
       put(y,column-3," / ",fg,3)
       put(y,column,visual("زبان خانه"),fg,x+w-11-column)
     display={"fa":"Persian","en":"English"}.get(state,state.upper()) if value==HOME_LANG_KEY else state.upper()
     put(y,x+w-11,("*" if value in changes else " ")+f"[{display}]",MINT+";1" if state=="on" or value==HOME_LANG_KEY else MUTED,10)
     self.settings_rows[y]=idx
   if self.notice:put(r-2,x,safe(self.notice),VIOLET,w)
   ribbon((("↑ ↓","Move"),("Space","Toggle"),("Ctrl+S","Apply"),("Esc","Back")))
  elif self.mode=="landing":
   for y in range(1,r+1):row(y)
   band(1,"Khat Home")
   stride=3 if r>=25 else (2 if r>=21 else 1)
   two_lines=stride>1
   tight=r<16
   title_to_end=(2 if tight else 3)+1+4*stride+(2 if two_lines else 1)+(0 if tight else 3)
   logo_h=min(8,max(0,r-title_to_end-5)) if self.logo and GRAPHICS else 0
   if logo_h<3:logo_h=0
   extra=logo_h+1 if logo_h else 0
   title=max(2,(r-title_to_end-extra)//2+extra)
   if logo_h:
    logo_w=max(10,round(29*logo_h/8))
    image=("logo",self.logo,LOGOID,(c-logo_w)//2+1,title-logo_h-1,logo_w,logo_h)
   english=self.home_lang=="en"
   center(title,"Khat" if english else "خط",VIOLET+";1")
   center(title+1,"Read and write in your terminal" if english else "خواندن و نوشتن متن در ترمینال",MUTED)
   self.landing_hits=[]
   card=min(52 if not two_lines else 36,c-6);left=(c-card)//2+1
   top_rule=title+(2 if tight else 3)
   put(top_rule,left,"─"*card,MUTED+";2",card)
   light=BAR.startswith("48;2;204")
   colors={"main":MINT,"help":MINT,"settings":VIOLET,
           "quit":"38;2;169;35;65" if light else "38;2;243;139;168"}
   for i,(shortcut,label,desc,kind) in enumerate(HOME_ACTIONS_EN if english else HOME_ACTIONS):
    y=top_rule+1+i*stride
    active=i==self.option
    hue=colors[kind] if active else MUTED
    bg=PICK if active else ""
    if active:put(y,left," "*card,bg,card)
    put(y,left+2 if english else left+card-3,shortcut,";".join(filter(None,(bg,hue,"1"))),1)
    if two_lines:
     label_v=visual(label)
     put(y,left+(card-cells(label_v))//2,label_v,";".join(filter(None,(bg,hue,"1" if active else ""))))
     center(y+1,desc,MUTED+";2")
    else:
     label_v=visual(label);desc_v=visual(desc)
     label_x=left+5 if english else left+1
     desc_x=left+17 if english else left+12
     put(y,label_x,label_v,";".join(filter(None,(bg,hue))),11 if english else 10)
     put(y,desc_x,desc_v,";".join(filter(None,(bg,MUTED,"2"))),max(0,left+card-desc_x-(1 if english else 4)))
    self.landing_hits.append((i,y,left,left+card-1))
    if two_lines:self.landing_hits.append((i,y+1,left,left+card-1))
   bottom_rule=top_rule+1+4*stride+(2 if two_lines else 1)
   put(bottom_rule,left,"─"*card,MUTED+";2",card)
   credit_y=bottom_rule+2
   author_name="Built by Pouya Bahrami" if english else "توسعه داده شده توسط پویا بهرامی"
   author=visual(author_name)
   label=" GitHub ↗ "
   if credit_y<=r-3:
    if cells(label)+cells(author)+4<=c:
     x=max(2,(c-cells(label)-cells(author)-2)//2+1)
     author_x=x if english else x+cells(label)+2
     link_x=x+cells(author)+2 if english else x
     put(credit_y,author_x,author,MUTED)
     s+=f"{ESC}]8;;{GITHUB}{ST}"+at(credit_y,link_x,label,BAR+";"+MINT+";1",cells(label))+f"{ESC}]8;;{ST}"
     self.credit_hit=(credit_y,link_x,link_x+cells(label)-1)
    else:center(credit_y,author_name,MUTED)
    center(credit_y+1,("Version: " if english else "نسخه: ")+VERSION,FAINT+";"+MUTED)
   keys=[("↑ ↓","Select"),("Enter","Open"),("F1","Help")]
   if self.menu_return or RETURN_MENU:keys.append(("Esc","Back"))
   ribbon(keys+[("Ctrl+Q",quit_label)])
  elif self.mode=="guide":
   for y in range(1,r+1):row(y)
   band(1,"Khat Nama",menu=True)
   center(3,"یک فایل باز کن و همون‌جا بخونش",MINT+";1")
   put(5,3,"khat README.md  ·  khat nama README.md",MUTED)
   put(7,3,"# "+visual("عنوان"),VIOLET)
   put(8,3,"**bold**  ·  [link](https://example.org)",MUTED)
   put(10 if r>13 else 9,3,visual("عنوان")+"  ·  bold  ·  link",MINT+";1")
   ribbon((("g / Enter","Open Khat Gard"),("Esc","Back")))
  elif self.mode=="still":
   for y in range(1,r+1):row(y)
   band(1,"Khat Nama",crumb(self.text_path),menu=True,separator=" › ")
   fill_to_edge(2,1,PICK)
   kind=self.text_path.suffix.lstrip(".").upper()
   put(2,3,f"{kind} preview" if kind else "Static preview",PICK+";"+VIOLET+";1",c-5)
   if self.preview:
    data,w,h=self.preview
    image=(self.preview_key,data,PREVIEWID,max(3,(c-w)//2),4,w,h)
   else:center(5,"پیش‌نمایش ثابت در این ترمینال یا برای این فایل در دسترس نیست",MUTED)
   keys=[("o / Ctrl+O","Open externally"),(MENU_LABEL,"Home"),("Esc","Back")]
   if self.text_path.suffix.lower()==".svg":keys.insert(0,("e / Ctrl+E","Edit"))
   ribbon(keys)
  elif self.mode=="text":
   for y in range(1,r+1):row(y)
   band(1,"Khat Nama",crumb(self.text_path),menu=True,separator=" › ")
   fill_to_edge(2,1,PICK)
   suffix=self.text_path.suffix.lower()
   kind="Markdown" if suffix in MARKDOWN else "Table" if self.document is not None else "Source" if suffix in HTML else "Text"
   put(2,3,kind,PICK+";"+VIOLET+";1")
   if self.find_query and not self.find_open:
    status="Match" if self.find_row is not None else "No match"
   elif self.text_count()>0:status=f"{self.scroll+1} / {self.text_count()}"
   else:status=""
   put(2,max(12,c-cells(status)-2),status,PICK+";"+MUTED)
   if self.document is not None:
    roles={"title":MINT+";1","heading":VIOLET+";1","caption":MUTED+";2",
           "border":VIOLET,"quote":MUTED+";3","bullet":BAR_FG,
           "code":MUTED,"table_head":BAR+";"+MINT+";1","table_alt":MUTED}
    lines=[self.document.row(i,visual,cells) for i in range(self.scroll,min(self.text_count(),self.scroll+r-6))]
    self.doc_width=max([cells(text) for _,text in lines]+[0])
    self.horizontal=min(self.horizontal,max(0,self.doc_width-c+6))
    for y,(role,line) in enumerate(lines,4):
     put(y,3,slice_cells(line,self.horizontal,c-6),PICK+";"+MINT if self.find_row==self.scroll+y-4 else roles.get(role,""),c-6)
    if self.horizontal:put(2,11,"←",PICK+";"+MUTED)
    if self.doc_width>self.horizontal+c-6:put(2,13,"→",PICK+";"+MUTED)
   else:
    for y,line in enumerate(self.text_lines[self.scroll:self.scroll+r-6],4):
     if self.find_row==self.scroll+y-4 or not styled(y,3,self.scroll+y-4,c-5):
      markdown=self.text_path.suffix.lower() in MARKDOWN
      if self.text_path.suffix.lower() in HTML:html_raw(y,3,line,c-5)
      else:
       val,title=readable_line(line,markdown)
       put(y,3,visual(val[:512].expandtabs(2)),PICK+";"+MINT+";1" if self.find_row==self.scroll+y-4 else MINT+";1" if title else "",c-5)
   keys=[("↑ ↓","Scroll"),("e / Ctrl+E","Edit"),("/ / Ctrl+F","Find"),(MENU_LABEL,"Home")]
   if self.document is not None:keys.insert(1,("← →","Pan"))
   if self.find_open:
    put(r-1,1," "*(c-1),BAR+";"+BAR_FG)
    put(r-1,2,"Find:",BAR+";"+MINT+";1")
    query=visual(self.find_query)
    rtl=next((ud.bidirectional(ch) for ch in self.find_query if ud.bidirectional(ch) in ("AL","R","L")),"L")!="L"
    put(r-1,8,("▏"+query) if rtl else (query+"▏"),BAR+";"+BAR_FG,max(1,c-23))
    put(r-1,max(9,c-12),"No match" if self.find_query and self.find_row is None else "Esc Cancel",BAR+";"+MUTED)
   else:ribbon(keys+[("? / F1","Help"),("Esc","Back")])
  else:
   for y in range(1,r+1):row(y)
   band(1,"Khat Gard",crumb(self.path),menu=True,separator=" › ")
   if self.notice:put(2,3,visual(self.notice),MUTED,c-5)
   self.list_w=max(25,min(c//2,58)) if c>=64 else c
   fill_to_edge(3,1,PICK)
   put(3,3,"Files",PICK+";"+VIOLET+";1")
   count=len(self.items)-(1 if self.items and self.items[0][0]==".." else 0)
   count_label=str(max(0,count))
   marked=bool(self.gard_marks or self.gard_descendants) and self.list_w>=20
   put(3,self.list_w-cells(count_label)-(6 if marked else 1),count_label,PICK+";"+MUTED)
   if marked:
    put(3,self.list_w-3,"S W",PICK+";"+MUTED,3)
    if self.list_w>=25:
     legend="S Staged · W Worktree"
     if self.gard_descendants:
      legend+=" · ● Changes inside" if self.list_w>=43 else ""
      if self.list_w<43:legend="S/W · ● Changes inside"
     put(4,3,legend,MUTED,self.list_w-4)
   height=r-6
   if self.index<self.offset:self.offset=self.index
   if self.index>=self.offset+height:self.offset=self.index-height+1
   for y,(entry,k) in enumerate(self.items[self.offset:self.offset+height],5):
    i=self.offset+y-5;enabled=k!="-";active=i==self.index
    badge=icon_for(entry,k)
    icon=("› " if active else "  ")+badge+" "
    label=visual(entry)+("/" if k=="dir" else "")
    pair=self.gard_marks.get(entry,("", ""))
    badges=[(code,i) for i,code in enumerate(pair) if code]
    descendant=self.gard_descendants.get(entry) if k=="dir" and entry!=".." else None
    status_width=5 if marked else 0
    background=PICK+";" if active else ""
    if active:put(y,1," "*self.list_w,PICK,self.list_w)
    icon_style=MINT+";1" if active else VIOLET if k=="dir" else FAINT if not enabled else MUTED
    put(y,1,icon,background+icon_style)
    best=max(badges,key=lambda mark:gard_status_rank(*mark),default=descendant)
    tint=gard_status_color(*best) if best is not None else (MINT if active else VIOLET if k=="dir" else FAINT if not enabled else "")
    name_x=cells(icon)+1
    put(y,name_x,label,";".join(filter(None,(PICK if active else "",tint,"1" if active else ""))),
        max(0,self.list_w-status_width-name_x+1))
    if status_width:
     x=self.list_w-status_width+2
     for code,slot in badges:
      put(y,x+slot*2,code,background+gard_status_color(code,slot)+";1",1)
     if descendant and not badges:
      put(y,x+1,"●",background+gard_status_color(*descendant)+";1",1)
   if c-self.list_w>=25:
    px=self.list_w+3
    for y in range(4,r-1):put(y,self.list_w+1,"│",MUTED+";2")
    put(3,self.list_w+1,"│",PICK+";"+MUTED)
    put(3,px,"Preview",PICK+";"+VIOLET+";1")
    if self.items:
     name,k=self.items[self.index]
     if px+12<c:
      put(3,px+8,"·",PICK+";"+MUTED)
      put(3,px+10,visual(name)+("/" if k=="dir" and name!=".." else ""),PICK+";"+MUTED,c-px-11)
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
     elif k=="-":
      deleted="D" in getattr(self,"gard_marks",{}).get(name,()) and not (self.path/name).exists()
      put(6,px,"Deleted from worktree" if deleted else visual("پیش‌نمایش موجود نیست  |  o برای باز کردن"),MUTED,c-px)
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
   ribbon((("Enter","Open"),("a","Actions"),("d","Diff"),("Backspace","Parent"),("o","Open externally"),(MENU_LABEL,"Home"),("? / F1","Help"),("Ctrl+Q",quit_label)))
   if self.gard_dialog:
    image=None
    width=min(67,c-6);left=1+(c-width)//2;top=max(3,(r-8)//2)
    edge="│";panel=BAR+";"+BAR_FG
    def box(y,text="",tone=BAR_FG):
     text=cut(text,width-4)
     put(y,left,edge+" "+text+" "*max(1,width-3-cells(text))+edge,BAR+";"+tone,width)
    action=self.gard_dialog
    title={"menu":"File actions","file":"New file","folder":"New folder","rename":"Rename","trash":"Move to Trash"}[action]
    frame=title+" "
    put(top,left,"╭─ "+frame+"─"*max(0,width-4-cells(frame))+"╮",BAR+";"+VIOLET,width)
    if action=="menu":
     for i,label in enumerate(gard_files.ACTIONS):
      selected=i==self.gard_choice
      box(top+1+i,("› " if selected else "  ")+str(i+1)+"  "+label,MINT+";1" if selected else BAR_FG)
     box(top+5,"1–4 Choose · Enter Open · Esc Cancel",MUTED)
     last=6
    elif action=="trash":
     name=self.gard_source[0].name
     box(top+1,visual(name),BAR_FG+";1")
     box(top+2,visual(compact_label(str(self.gard_source[0].parent),width-4,"/")),MUTED)
     box(top+3,self.gard_error or "1 Move to Trash  ·  Esc Cancel","38;2;243;139;168")
     last=4
    else:
     name=visual(self.gard_name);rtl=next((ud.bidirectional(ch) for ch in self.gard_name if ud.bidirectional(ch) in ("L","R","AL")),"L")!="L"
     box(top+1,"Name:",MUTED)
     box(top+2,("▏"+name) if rtl else (name+"▏"),MINT+";1" if self.gard_replace else BAR_FG)
     box(top+3,self.gard_error or "Enter Save  ·  Esc Cancel",MUTED)
     last=4
    put(top+last,left,"╰"+"─"*(width-2)+"╯",BAR+";"+VIOLET,width)
  key=image[0:1]+image[2:] if image else None
  # Erase an old placement on selection, view change, resize or before a child
  # program draws. Uploaded logo pixels stay transparent in Ghostty.
  if GRAPHICS and (image or key!=self.painted_img or force_paint):
   s+=deletion(LOGOID)+deletion(PREVIEWID)
   if image: s+=kitten(*image[1:])
   self.painted_img=key
  flush_header()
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
       if self.mode=="settings" and not self.settings_pending and khat_settings.fingerprint()!=self.settings_stamp:
        self.read_settings();self.dirty=True
       self.maybe_refresh_text()
       if self.find_pending:
        self.find_pending=False;self.seek_text()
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
      viewport=(self.index,self.offset,self.horizontal,self.reader_details_scroll) if self.mode=="reader" else None
      self.cancel()
      child_env=dict(os.environ)
      if self.mode=="reader" and self.reader_selection is not None:
       child_env["KHAT_KHAN_LINE"], child_env["KHAT_KHAN_EXPECT"]=self.reader_selection
       self.reader_selection=None
      if self.mode in ("text","still") and self.want[1:2]==["negar"]:
       child_env["MICRO_RTL_PARENT_MDD"]="1"
       if getattr(self,"nama_selection",None):
        child_env["KHAT_KHAN_LINE"], child_env["KHAT_KHAN_EXPECT"], child_env["KHAT_SELECT_RANGE"]=self.nama_selection
        self.nama_selection=None
      try:
       if self.want_reader is None:
        subprocess.run(self.want,check=False,env=child_env)
       else:
        command,root,label,remote,*read_only=self.want_reader
        self.want_reader=None
        child_env["KHAT_COMMAND_LABEL"]=label
        if remote or any(read_only):child_env["KHAT_DIFF_READ_ONLY"]="1"
        with tempfile.TemporaryFile(buffering=0) as output:
         subprocess.run(command,cwd=root,stdout=output,stderr=subprocess.DEVNULL,
                        timeout=15 if remote else 5,check=True)
         output.seek(0)
         if not output.read(1):self.notice="No changes in this view"
         else:
          output.seek(0)
          subprocess.run(self.want,stdin=output,cwd=root,check=False,env=child_env)
      except (OSError,subprocess.SubprocessError):self.notice="Could not open this view"
      self.want=None
      if viewport is not None:self.index,self.offset,self.horizontal,self.reader_details_scroll=viewport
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

def reader(source):
 if sys.stdin.isatty():
  print("Khat Khan reads piped command output. Try: git diff | khat khan");return 0
 if not sys.stdout.isatty():
  shutil.copyfileobj(sys.stdin.buffer,sys.stdout.buffer);return 0
 try:data=read_stream(sys.stdin.buffer)
 except (OSError,ValueError) as err:
  print(err,file=sys.stderr);return 2
 try:
  with open("/dev/tty","rb",buffering=0) as tty_input:
   os.dup2(tty_input.fileno(),sys.stdin.fileno())
 except OSError:
  sys.stdout.write(input_text(data));return 0
 mode,out={"grep":parse_grep,"paths":parse_paths,"log":parse_log,
           "status":parse_status,"pr":parse_pr,"diagnostics":parse_diagnostics}.get(source,auto_format)(data)
 label=safe(os.environ.get("KHAT_COMMAND_LABEL","")[:2048]).strip()
 if not out and source=="auto":
  # A plain empty pipe contains no producer metadata; only infer from a known label.
  try:tokens=shlex.split(label)
  except ValueError:tokens=[]
  while len(tokens)>1 and tokens[0]=="git" and tokens[1]=="--no-pager":del tokens[1]
  if tokens[:2] in (["git","diff"],["git","show"]) or tokens[:3]==["gh","pr","diff"]:mode="diff"
  elif tokens[:1]==["rg"]:mode="grep"
  elif tokens[:1]==["find"]:mode="paths"
 root=Path.cwd()
 if mode in ("diff","status","log"):
  try:
   top=subprocess.run(["git","rev-parse","--show-toplevel"],capture_output=True,timeout=1,check=True)
   root=Path(os.fsdecode(top.stdout.removesuffix(b"\n")))
  except (OSError,subprocess.SubprocessError):root=None
 app=UI("reader",Path.cwd())
 app.reader_kind,app.reader_rows,app.reader_root=mode,out,root
 app.reader_readonly=os.environ.get("KHAT_DIFF_READ_ONLY")=="1"
 if app.reader_readonly:app.reader_root=None
 app.reader_pr_url=next((x.expected for x in out if x.kind=="pr-title"),None) if os.environ.get("KHAT_PR_ACTION")=="1" else None
 app.reader_command=label
 app.reader_selection=None
 app.reader_numbers=max(3,min(7,max((len(str(max(row.old or 0,row.new or 0))) for row in out),default=3)))
 files=plus=minus=0
 group=None;app.reader_sections=[];app.reader_row_group={};app.reader_hunks={}
 app.reader_commit_info=parse_commit_metadata(out) if mode=="diff" else {}
 app.reader_log_cache=OrderedDict()
 app.reader_rebasing=mode=="status" and rebase_in_progress(root)
 if mode=="status" and source=="auto" and input_text(data[:512]).startswith(
   ("On branch ","HEAD detached ","HEAD (no branch)","interactive rebase in progress","rebase in progress")):
  app.reader_root=Path.cwd()
 app.reader_group_counts={};app.reader_stats={}
 for row in out:
  if row.group and mode in ("grep","diagnostics","status"):
   app.reader_group_counts[row.group]=app.reader_group_counts.get(row.group,0)+1
  token=(row.severity or row.kind) if mode=="diagnostics" else row.kind
  app.reader_stats[token]=app.reader_stats.get(token,0)+1
 for row in out:
  if row.kind=="file":
   files+=1;group=[row,0,0];app.reader_sections.append(group)
  elif row.kind=="hunk":
   app.reader_hunks[files]=app.reader_hunks.get(files,0)+1
  elif row.kind=="plus":
   plus+=1
   if group is not None:group[1]+=1
  elif row.kind=="minus":
   minus+=1
   if group is not None:group[2]+=1
  app.reader_row_group[id(row)]=files
 app.reader_totals=files or int(bool(plus or minus)),plus,minus
 app.reader_layout()
 app.run()
 return 0

def main():
 if len(sys.argv)!=3 or sys.argv[1] not in ("landing","browser","open","reader","settings"):return 2
 mode=sys.argv[1]
 # Convert termination to normal unwinding so termios is restored.
 for sig in (signal.SIGTERM,signal.SIGHUP):
  signal.signal(sig,lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
 if mode=="reader":
  try:return reader(sys.argv[2])
  except KeyboardInterrupt:return 130
 if mode=="open" and Path(sys.argv[2]).suffix.lower() not in STATIC_FORMATS and contents(sys.argv[2]) is None:
  print("KHAT: not a readable text file.",file=sys.stderr);return 2
 if not (sys.stdin.isatty() and sys.stdout.isatty()):print("KHAT requires a terminal.");return 2
 try:UI(mode,Path(os.path.abspath(sys.argv[2]))).run()
 except KeyboardInterrupt:return 130
 return 0
if __name__=="__main__":sys.exit(main())
