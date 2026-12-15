
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path
src=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=True)
paths=set()
pattern=re.compile(r"(/[^\s]*?/registry/src/[^/\s]+/[^/\s]+)/")
for dep in src.rglob("*.d"):
 for path in pattern.findall(dep.read_text(errors="replace")):paths.add(path)
rows=[]
for path in sorted(map(Path,paths)):
 try:meta=tomllib.loads((path/"Cargo.toml").read_text())["package"]
 except (OSError,ValueError,KeyError):continue
 name=meta["name"]
 version=meta["version"]
 target=dest/f"{name}-{version}"
 target.mkdir(exist_ok=True)
 candidates=[p for p in path.iterdir() if p.is_file() and re.match(r"(?i)^(LICENSE|COPYING|NOTICE|COPYRIGHT|UNLICENSE)(?:[_.-]|$)",p.name)]
 if meta.get("license-file"):
  item=path/meta["license-file"]
  if item.is_file() and item not in candidates:candidates.append(item)
 if (path/"LICENSES").is_dir():
  candidates.extend(p for p in (path/"LICENSES").iterdir() if p.is_file())
 files=[]
 for f in candidates:
  if f.resolve().is_relative_to(path.resolve()):
   shutil.copyfile(f,target/f.name);files.append(f.name)
 rows.append({"crate":name,"version":version,"license":meta.get("license",""),"notice_files":sorted(files),"repository":meta.get("repository",""),"registry_source":f"https://crates.io/api/v1/crates/{name}/{version}/download"})
 if str(meta.get("license","")).startswith("MPL") or "MPL-" in str(meta.get("license","")):
  home=path.parents[2]
  archives=list((home/"cache").glob(f"*/{path.name}.crate"))
  if archives:
   folder=dest/"corresponding-source";folder.mkdir(exist_ok=True)
   shutil.copyfile(archives[0],folder/archives[0].name)
(dest/"cargo-inventory.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
print(len(rows),"compiled Rust packages (including host-side build tools)")
for r in rows:
 if not r["notice_files"]:print("Missing bundled license file",r["crate"],r["version"],r["license"])

