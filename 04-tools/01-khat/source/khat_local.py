
"""Local text-key shortcuts and non-active SVG input."""
import os
import re
from xml.etree import ElementTree as XML

SVG_LIMIT=512*1024
SVG_NS="http://www.w3.org/2000/svg"
XLINK_NS="http://www.w3.org/1999/xlink"
FRAGMENT=re.compile(r"#[a-zA-Z0-9_:.-]+\Z")
SVG_TAGS=set(("svg g defs symbol use path rect circle ellipse line polyline polygon "
 "title desc text tspan textPath linearGradient radialGradient stop pattern "
 "marker clipPath mask filter feBlend feColorMatrix feComponentTransfer feComposite "
 "feDiffuseLighting feDisplacementMap feDistantLight feDropShadow feFlood "
 "feFuncA feFuncB feFuncG feFuncR feGaussianBlur feMerge feMergeNode feMorphology "
 "feOffset fePointLight feSpecularLighting feSpotLight feTile feTurbulence").split())

def sanitized_svg(raw):
 if not raw or len(raw)>SVG_LIMIT or b"\0" in raw or re.search(rb"<!\s*(?:DOCTYPE|ENTITY)",raw,re.I):return None
 try:
  root=XML.fromstring(raw)
  if root.tag not in ("svg","{"+SVG_NS+"}svg"):return None
  nodes=0
  def clean(node,depth):
   nonlocal nodes
   nodes+=1
   if nodes>4096 or depth>64:raise ValueError("SVG complexity limit")
   for k,v in list(node.attrib.items()):
    key=k.rsplit("}",1)[-1].lower()
    if (k.startswith("{") and k!="{"+XLINK_NS+"}href") or key.startswith("on"):
     del node.attrib[k];continue
    value=v.strip()
    if key in {"href","src"}:
     if not FRAGMENT.fullmatch(value):del node.attrib[k]
     continue
    if "\\" in value or "@" in value or "/*" in value or re.search(r"(?i)(?:data:|file:|https?:|javascript:|//)",value):
     del node.attrib[k];continue
    urls=list(re.finditer(r"(?i)\burl\s*\(\s*([^)]*)\)",value))
    if "url" in value.lower() and (not urls or any(not FRAGMENT.fullmatch(m[1].strip().strip("\"'")) for m in urls)):
     del node.attrib[k]
   for child in list(node):
    if child.tag not in SVG_TAGS and not (child.tag.startswith("{"+SVG_NS+"}") and child.tag.rsplit("}",1)[-1] in SVG_TAGS):node.remove(child)
    else:clean(child,depth+1)
  clean(root,0)
  return XML.tostring(root,encoding="utf-8")
 except (XML.ParseError,ValueError,RecursionError):return None

_COMMON={"؟":"?","۱":"1","۲":"2","١":"1","٢":"2"}
# Explicit layout values avoid ambiguous text generation on keypress.
_APPLE={"ث":"e","خ":"o","ض":"q","ا":"h","ت":"j","ن":"k","ل":"g",
        "ر":"n","ذ":"c","س":"s","ب":"f","ق":"r","ف":"t","ظ":"z","ص":"w",
        "ژ":"/","چ":"]","ج":"[","ُ":"T","أ":"N"}
_ISIRI=dict(_APPLE, **{"د":"n","ز":"c"});_ISIRI.pop("ر",None)
_QWERTY=dict(zip("عظقهجکگن","eoqhjkgn"))
_LAYOUT={"isiri":_ISIRI,"qwerty":_QWERTY}

def persian_shortcut(k):
 try:c=k.decode("utf-8")
 except UnicodeError:return k
 table=_LAYOUT.get(os.environ.get("KHAT_PERSIAN_LAYOUT",""),_APPLE)
 return _COMMON.get(c,table.get(c,c)).encode("utf-8")

def translated_csi(key):
 if key in (b"\x1bOP",b"\x1b[1P",b"\x1b[11~"):return b"\x1f"
 legacy=re.fullmatch(rb"\x1b\[27;(\d+);(\d+)~",key)
 if legacy:key=b"\x1b["+legacy[2]+b";"+legacy[1]+b"u"
 k=re.fullmatch(rb"\x1b\[(\d+)(?::(\d*))?(?::(\d+))?(?:;(\d+)(?::([123]))?)?(?:;[\d:]+)?u",key)
 if not k:return persian_shortcut(key)
 if k[5]==b"3":return b""
 modifier=(int(k[4] or b"1")-1)&~(64|128)
 if modifier not in (0,1,4,5):return key
 base=int(k[3] or k[1])
 try:text=chr(base).encode("utf-8")
 except (ValueError,UnicodeError):return key
 text=persian_shortcut(text)
 if modifier&4:
  ctl=text.lower()
  if ctl in (b"/",b"_",b"?"):return b"\x1f"
  if ctl==b"[":return b"\x1b"
  if len(ctl)==1 and (ctl==b"\\" or b"a"<=ctl<=b"z"):return bytes([ctl[0]&31])
  return key
 if k[2] and modifier&1:
  try:return persian_shortcut(chr(int(k[2])).encode("utf-8"))
  except (ValueError,UnicodeError):return text
 return text


# Reader is navigation-only. Prefer the physical Latin key when the
# terminal provides it; accept legacy Persian characters without touching
# editor or search input.
def reader_shortcut(key):
 event=re.fullmatch(rb"\x1b\[(\d+)(?::(\d*))?(?::(\d+))?(?:;(\d+)(?::([123]))?)?(?:;[\d:]+)?u",key)
 if event:
  flags=(int(event[4] or b"1")-1)&~(64|128)
  if event[5]==b"3":return b""
  if int(event[1])==57365 and not flags:return b"\x1bOQ"
  if flags in (0,1) and event[3]:
   base=int(event[3])
   if 97<=base<=122:return bytes([base-32 if flags else base])
  if flags in (0,1):
   try:raw=chr(int(event[1])).encode("utf-8")
   except (ValueError,UnicodeError):return key
  else:return key
 else:raw=key;flags=0
 # Apple Persian sends و on the physical M key; Apple Persian QWERTY
 # sends م and the system ISIRI layout sends پ.
 aliases={"و":"m","م":"m","پ":"m","ئ":"m","د":"n","أ":"N","ٔ":"N","ع":"e","ث":"e","ق":"q","چ":"]","ج":"[","ی":"d","ي":"d"}
 try:mapped=aliases.get(raw.decode("utf-8"))
 except UnicodeError:return key
 if mapped:return (mapped.upper() if flags else mapped).encode()
 return key
