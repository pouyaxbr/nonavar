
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
_APPLE=dict(zip("ثخضاتنلر","eoqhjkgn"))
_ISIRI=dict(zip("ثخضاتنلد","eoqhjkgn"))
_QWERTY=dict(zip("عظقهجکگن","eoqhjkgn"))
_LAYOUT={"isiri":_ISIRI,"qwerty":_QWERTY}

def persian_shortcut(k):
 try:c=k.decode("utf-8")
 except UnicodeError:return k
 table=_LAYOUT.get(os.environ.get("KHAT_PERSIAN_LAYOUT",""),_APPLE)
 return _COMMON.get(c,table.get(c,c)).encode("utf-8")

def translated_csi(key):
 k=re.fullmatch(rb"\x1b\[(\d+)(?::(\d*))?(?::(\d+))?(?:;(\d+)(?::([123]))?)?(?:;[\d:]+)?u",key)
 if not k:return persian_shortcut(key)
 if k[5]==b"3":return b""
 modifier=int(k[4] or b"1")-1
 if modifier not in (0,1,4,5):return key
 base=int(k[3] or k[1])
 try:text=chr(base).encode("utf-8")
 except (ValueError,UnicodeError):return key
 text=persian_shortcut(text)
 if modifier&4:
  ctl=text.lower()
  if len(ctl)==1 and (ctl==b"\\" or b"a"<=ctl<=b"z"):return bytes([ctl[0]&31])
  return key
 if k[2] and modifier&1:
  try:return persian_shortcut(chr(int(k[2])).encode("utf-8"))
  except (ValueError,UnicodeError):return text
 return text

