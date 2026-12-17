"""Structured, read-only rendering input for Khat Khan. No pager subprocess."""
import base64
import binascii
import json
import os
import re
import subprocess
import unicodedata as ud
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from typing import Optional, Tuple

LIMIT = 4 * 1024 * 1024
HUNK = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: |$)')
TOKEN = re.compile(r'[\w\u200c\u200d]+|\s+|[^\w\s]', re.UNICODE)
ESCAPE = re.compile(r'\x1b(?:\[[0-?]*[ -/]*[@-~]|[\]P_^X](?:[^\x07\x1b]|\x1b(?!\\))*(?:\x07|\x1b\\|$)|[@-_])')
C_ESCAPE = re.compile(rb'\\([0-7]{1,3}|.)')
C_CODES = {b't': b'\t', b'n': b'\n', b'r': b'\r', b'\\': b'\\',
           b'"': b'"', b'a': b'\a', b'b': b'\b', b'v': b'\v', b'f': b'\f'}


@dataclass
class Row:
    kind: str
    text: str
    path: Optional[str] = None
    old: Optional[int] = None
    new: Optional[int] = None
    marks: Tuple[Tuple[int, int], ...] = field(default_factory=tuple)
    label: Optional[str] = None
    expected: Optional[str] = None
    column: Optional[int] = None
    severity: Optional[str] = None
    group: Optional[str] = None
    refs: Tuple[str, ...] = field(default_factory=tuple)


def input_text(data):
    # Never trust input ANSI, even hyperlinks or color. Khat owns terminal modes.
    text = ESCAPE.sub('', data.decode('utf-8-sig', 'replace')).replace('\r\n', '\n')
    return ''.join(
        c if c in '\n\t\u200c\u200d' or not ud.category(c).startswith('C')
        else '�' for c in text
    )


def header_path(value):
    # core.quotePath emits UTF-8 bytes as octal; tabs delimit diff timestamps.
    value = value.split('\t', 1)[0]
    if value.startswith('"') and value.endswith('"'):
        def escaped(match):
            code = match[1]
            return bytes([int(code, 8) & 255]) if code[:1] in b'01234567' else C_CODES.get(code, code)
        value = C_ESCAPE.sub(escaped, value[1:-1].encode()).decode('utf-8', 'surrogateescape')
    if value == '/dev/null':
        return None
    return value


def tokenize(line):
    return [(m.group(), m.start(), m.end()) for m in TOKEN.finditer(line)]


def annotate(removed, added):
    # Bound work for generated files/long lines. Keep unmatched lines as-is.
    if len(removed) * len(added) > 400:
        return
    candidates = [tokenize(r.text) if len(r.text) <= 512 else [] for r in added]
    start = 0
    for before in removed:
        if len(before.text) > 512:
            continue
        a = tokenize(before.text)
        if not a:
            continue
        for i in range(start, min(start + 8, len(added))):
            b = candidates[i]
            if not b:
                continue
            matcher = SequenceMatcher(None, [t[0] for t in a], [t[0] for t in b], autojunk=False)
            weight = sum(len(t[0].strip()) for t in a+b)
            same = sum(len(t[0].strip()) for m in matcher.get_matching_blocks() for t in a[m.a:m.a+m.size])
            if not same or (weight-2*same) / max(1, weight) > .6:
                continue
            def span(tokens, lo, hi):
                return [(tokens[lo][1], tokens[hi-1][2])] if hi > lo else []
            left, right = [], []
            for op, a0, a1, b0, b1 in matcher.get_opcodes():
                if op != 'equal':
                    left.extend(span(a, a0, a1))
                    right.extend(span(b, b0, b1))
            before.marks, added[i].marks = tuple(left), tuple(right)
            start = i + 1
            break


def parse(data):
    text = input_text(data)
    lines = text.split('\n')
    if lines[-1] == '':
        lines.pop()
    git = any(line.startswith('diff --git ') for line in lines)
    # Combined hunks and word-diff have different coordinate rules.
    if any(line.startswith(('diff --cc ', 'diff --combined ', '@@@ ')) for line in lines) or (
        git and any(line.startswith(('[-','{+','~')) for line in lines)
    ):
        return 'text', [Row('text', t) for t in lines]
    # A standalone GNU unified diff needs three consecutive structural headers.
    unified = any(a.startswith('--- ') and b.startswith('+++ ') and HUNK.match(c)
                  for a, b, c in zip(lines, lines[1:], lines[2:]))
    if not git and not unified:
        return 'text', [Row('text', t) for t in lines]
    rows = []
    minus, plus = [], []
    path = None
    old = new = left = right = 0
    git_prefix = False
    file_row = None
    old_path = None

    def flush():
        annotate(minus, plus)
        minus.clear()
        plus.clear()

    for index, line in enumerate(lines):
        if line.startswith(('diff --git ', 'diff --cc ', 'diff --combined ', 'commit ')):
            left = right = 0
            path = old_path = None
            file_row = None
            git_prefix = line.startswith('diff --git ')
            kind = 'file' if line.startswith('diff ') else 'meta'
        elif left or right:
            marker = line[:1]
            if marker == '-' and left:
                row = Row('minus', line[1:], old=old)
                if plus:
                    flush()
                minus.append(row)
                rows.append(row)
                left -= 1
                old += 1
                continue
            if marker == '+' and right:
                row = Row('plus', line[1:], path=path, new=new)
                plus.append(row)
                rows.append(row)
                right -= 1
                new += 1
                continue
            if marker == ' ' and left and right:
                flush()
                rows.append(Row('context', line[1:], path, old, new))
                left -= 1
                right -= 1
                old += 1
                new += 1
                continue
            if line == r'\ No newline at end of file':
                rows.append(Row('meta', line))
                continue
            left = right = 0
            kind = 'meta'
        elif git_prefix and file_row and line.startswith(("rename from ", "copy from ")):
            old_path = header_path(line.split(" ", 2)[2])
            kind = 'meta'
        elif git_prefix and file_row and line.startswith(("rename to ", "copy to ")):
            name = header_path(line.split(" ", 2)[2])
            if name:
                file_row.label = f"{old_path} → {name}" if old_path else name
                file_row.path = name
            kind = 'meta'
        elif line.startswith('+++ ') and index and lines[index-1].startswith('--- '):
            path = header_path(line[4:])
            if git_prefix and path and path.startswith('b/'):
                path = path[2:]
            # Only trust jump metadata for standard Git old/new path prefixes.
            if not git_prefix or not line[4:].startswith(('b/', '"b/')):
                path = None
            kind = 'path'
            if file_row:
                file_row.label = (f'{old_path} → {path}' if path and old_path and path != old_path and file_row.label else path or old_path)
                file_row.path = path
        elif line.startswith('--- ') and index+1 < len(lines) and lines[index+1].startswith('+++ '):
            kind = 'path'
            old_path = header_path(line[4:])
            if git_prefix and old_path and old_path.startswith('a/'):
                old_path = old_path[2:]
        elif (h := HUNK.match(line)) and (git_prefix or unified):
            old, new = int(h[1]), int(h[3])
            left, right = int(h[2] or 1), int(h[4] or 1)
            kind = 'hunk'
        else:
            kind = 'meta'
        flush()
        row = Row(kind, line, path if kind == 'path' else None)
        if kind == 'file':
            file_row = row
        elif kind == 'path':
            name = header_path(line[4:])
            row.label = line[:4] + (name or '/dev/null')
        rows.append(row)
    flush()
    return 'diff', rows


def jump(row, root):
    """Existing worktree files only. Refuse absolute paths, traversal and links out."""
    if not row.path or root is None:
        return None
    relative = Path(row.path)
    if relative.is_absolute() or '..' in relative.parts:
        return None
    try:
        root = root.resolve(strict=True)
        target = (root / relative).resolve(strict=True)
        target.relative_to(root)
        return (target, row.new or 1) if target.is_file() or target.is_dir() else None
    except (OSError, RuntimeError, ValueError):
        return None


def read_stream(stream):
    data = stream.read(LIMIT+1)
    if len(data) > LIMIT:
        raise ValueError(f'Khat Khan accepts up to {LIMIT//(1024*1024)} MiB per view.')
    return data


def _rg_bytes(box):
    if 'text' in box:
        return box['text'].encode('utf-8')
    return base64.b64decode(box['bytes'], validate=True)


def parse_grep(data):
    rows = []
    for line in input_text(data).splitlines():
        # Prefer ripgrep JSON for paths with colons and native match spans.
        m = re.match(r'^(.+?):([1-9][0-9]{0,8}):(.*)$', line)
        if line.startswith('{'):
            try:
                event = json.loads(line)
                if event['type'] in ('begin','end','summary','context'):
                    continue
                if event['type'] == 'match':
                    value = event['data']
                    name = os.fsdecode(_rg_bytes(value['path']))
                    raw = _rg_bytes(value['lines']).rstrip(b'\r\n')
                    number = value['line_number']
                    if type(number) is not int or number < 1:
                        raise ValueError('invalid line number')
                    content = input_text(raw)
                    marks = []
                    column = None
                    if '\n' not in content and len(raw) <= 8192 and '\x1b' not in content and b'\x1b' not in raw:
                        for hit in value['submatches'][:128]:
                            start, end = hit['start'], hit['end']
                            if type(start) is int and type(end) is int and 0 <= start < end <= len(raw):
                                first, last = len(input_text(raw[:start])), len(input_text(raw[:end]))
                                marks.append((first,last))
                                if column is None: column = first+1
                    rows.append(Row('match',content.replace('\n','↵'),name,new=number,marks=tuple(marks),
                                    expected=content if '\n' not in content else None,column=column,group=name))
                    continue
            except (ValueError,TypeError,AttributeError,KeyError,UnicodeError,binascii.Error):
                pass
        if m:
            rows.append(Row('match', m[3], m[1], new=int(m[2]), expected=m[3], group=m[1]))
        elif line:
            rows.append(Row('text', line))
    return 'grep', rows


def parse_diagnostics(data):
    rows = []
    patterns = (
        r'^(?P<path>.+?)\((?P<line>[1-9][0-9]{0,8}),(?P<col>[1-9][0-9]{0,8})\):\s*(?P<sev>fatal error|error|warning|note|info)\b[: ]* (?P<body>.*)$',
        r'^(?P<path>.+?):(?P<line>[1-9][0-9]{0,8})(?::(?P<col>[1-9][0-9]{0,8}))?:\s*(?P<sev>fatal error|error|warning|note|info)\b[: ]* (?P<body>.*)$',
    )
    for line in input_text(data).splitlines():
        m = next((match for p in patterns if (match := re.match(p,line,re.I))),None)
        if m:
            name = m['path']
            sev = m['sev'].lower().removeprefix('fatal ')
            rows.append(Row('diagnostic',m['body'],name,new=int(m['line']),
                            column=int(m['col']) if m['col'] else None,severity=sev,group=name))
        else:
            rows.append(Row('text',line))
    return 'diagnostics',rows


def split_refs(text):
    # Refs printed by --decorate have no spaces, except the HEAD arrow.
    m = re.match(r'^\(([^()]+)\) (.*)$', text)
    if not m:
        return text, ()
    refs = tuple(m[1].split(', '))
    if all(re.fullmatch(r'(?:HEAD -> |tag: )?[^\s,()]+', r) for r in refs):
        return m[2], refs
    return text, ()


def status_branch(line):
    text = line.removeprefix('## ')
    m = re.fullmatch(r'(.+?)(?:\.\.\.(.+?))?(?: \[([^\]]+)\])?', text)
    if not m or not m[2]:
        return f'Branch: {text}'
    relation = m[3] or 'up to date'
    return f'{m[1]}  →  {m[2]}  ·  {relation} (last fetched)'


def parse_diff_stat(rows):
    sample = [r.text for r in rows if r.text.strip()]
    summary = re.compile(r'^\s*\d+ files? changed(?:, \d+ insertions?\(\+\))?(?:, \d+ deletions?\(-\))?\s*$')
    if not sample or not summary.match(sample[-1]):
        return None
    result = []
    for line in sample[:-1]:
        m = re.fullmatch(r'\s*(.*?)\s+\|\s+(\d+\s*[+-]*|Bin\s+\d+\s+->\s+\d+\s+bytes)\s*',line)
        if not m:
            return None
        result.append(Row('stat-file',m[1],label=m[2]))
    return ('stat',result+[Row('group',sample[-1].strip())]) if result else None


def parse_log(data):
    lines = input_text(data).splitlines()
    one_line = re.compile(r'^([*| /\\_.-]*)([0-9a-f]{4,64}) (.*)$')
    medium = re.compile(r'^([*| /\\_.-]*)commit ([0-9a-f]{4,64})(?: (.*))?$')
    if not any(medium.match(line) for line in lines):
        rows = []
        for line in lines:
            m = one_line.match(line)
            if m:
                subject,refs=split_refs(m[3])
                rows.append(Row('commit',subject,label=m[2],group=m[1],refs=refs))
            else:rows.append(Row('text',line))
        return 'log',rows
    rows = []
    i = 0
    while i < len(lines):
        match = medium.match(lines[i])
        if not match:
            if lines[i].strip(): rows.append(Row("text",lines[i]))
            i += 1
            continue
        i += 1
        subject = ""
        connectors = []
        while i < len(lines) and not medium.match(lines[i]):
            line = lines[i]
            shaped = re.sub(r"^[| /\\_.-]+(?= {4}\S)","",line)
            stripped = line.lstrip(" |/\\")
            if stripped.startswith(("diff --git", "@@ ", "+++", "---")): break
            if shaped.startswith("    ") and shaped.strip() and not subject: subject = shaped.strip()
            elif match[1] and re.fullmatch(r"[| /\\_.-]*[\\/][| /\\_.-]*",line):
                connectors.append(Row("text",line))
            i += 1
        decoration = (match[3] or "").strip()
        label,refs=split_refs(f'{decoration} {subject}'.strip()) if decoration else (subject,())
        rows.append(Row("commit",label or "(no commit message)",label=match[2][:8],group=match[1],
                        expected=match[2],refs=refs))
        rows.extend(connectors)
    return "log",rows


def rebase_in_progress(root):
    """Use Git's own worktree paths; a git am session is not a rebase."""
    if root is None:
        return False
    try:
        result = subprocess.run(
            ['git','rev-parse','--path-format=absolute','--git-path','rebase-merge',
             '--git-path','rebase-apply'],
            cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            check=True,timeout=.35)
        merge, apply = (Path(os.fsdecode(x)) for x in result.stdout.splitlines())
        return merge.is_dir() or (apply.is_dir() and (apply/'rebasing').is_file())
    except (OSError,ValueError,subprocess.SubprocessError):
        return False


def parse_status(data):
    rows = []
    nul = b'\0' in data
    parts = iter(data.split(b'\0') if nul else data.splitlines())
    for line in parts:
        if not line:
            continue
        if line.startswith(b'## '):
            rows.append(Row('branch',status_branch(input_text(line))))
            continue
        if len(line)<4 or line[2:3]!=b' ' or any(c not in b' MTADRCU?!' for c in line[:2]):
            rows.append(Row('text',input_text(line)))
            continue
        state = line[:2].decode()
        raw = line[3:]
        prior = None
        if nul:
            name = os.fsdecode(raw)
            if set(state) & {'R','C'}:
                prior = os.fsdecode(next(parts,b''))
        else:
            display = input_text(raw)
            if set(state) & {'R','C'} and ' -> ' in display:
                prior, display = display.rsplit(' -> ',1)
                prior = header_path(prior)
            name = header_path(display)
        if state in ('DD','AU','UD','UA','DU','AA','UU'):
            groups = ['Conflict']
        elif state in ('??','!!'):
            groups = ['Untracked' if state=='??' else 'Ignored']
        else:
            groups = (['Staged'] if state[0]!=' ' else [])+(['Unstaged'] if state[1]!=' ' else [])
        title = f'{prior} → {name}' if prior else name or input_text(raw)
        for group in groups:
            rows.append(Row('status',title,name,label=state,group=group))
    order = {k:i for i,k in enumerate((None,'Conflict','Staged','Unstaged','Untracked','Ignored'))}
    return 'status',sorted(rows,key=lambda row:order[row.group])


def commit_detail_lines(data):
    """Fixed-field local git show response, keeping any subject punctuation."""
    fields=data.rstrip(b"\r\n").split(b"\0",6)
    if len(fields)==4: # Compatibility with machine input from earlier previews.
        return [label + ": " + input_text(value).replace("\n"," ")
                for label,value in zip(("Commit","Author","Date","Subject"),fields)]
    if len(fields) not in (5,7):
        return []
    commit,author,committer,date=[input_text(x).replace("\n"," ") for x in fields[:4]]
    authored,parents=(input_text(fields[4]), input_text(fields[5]).split()) if len(fields)==7 else (date,[])
    message=input_text(fields[-1]).splitlines()
    out=[f"Commit: {commit}",f"Author: {author}"+(f"  ·  Committer: {committer}" if committer!=author else ""),
         f"Date: {date}"]
    if authored!=date:out.append(f"Authored: {authored}")
    if len(parents)>1:out.extend(f"Parent {i}: {p}" for i,p in enumerate(parents,1))
    out.append("Subject: "+(message[0] if message else "(no commit message)"))
    out.extend(message[1:])
    return out


def parse_commit_metadata(rows):
    meta = {}
    for row in rows:
        if row.kind == 'file':
            break
        if row.kind != 'meta':
            continue
        line = row.text
        for prefix,key in (('commit ','commit'),('Author:','author'),('Date:','date')):
            if line.startswith(prefix):
                meta[key] = line[len(prefix):].strip()
        if 'commit' in meta and 'subject' not in meta and line.startswith('    ') and line.strip():
            meta['subject']=line.strip()
    return meta


def parse_pr(data):
    """Structured read-only output from gh pr view --json."""
    try:
        p = json.loads(input_text(data))
        if not isinstance(p, dict) or type(p.get("number")) is not int:
            raise ValueError("not a PR object")
    except (ValueError, TypeError):
        return "pr", [Row("text", line) for line in input_text(data).splitlines()]
    def clean(value):
        return " ".join(input_text(str(value).encode("utf-8", "replace")).split())
    def profile(value):
        return clean(value.get("login", "")) if isinstance(value, dict) else ""
    state = "DRAFT" if p.get("isDraft") else clean(p.get("state") or "OPEN")
    review = clean(p.get("reviewDecision") or "AWAITING REVIEW").replace("_", " ")
    title = f"#{p['number']}  {clean(p.get('title', ''))}"
    url=p.get("url")
    target=(url if isinstance(url,str) and re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/pull/"+str(p["number"]),url) else None)
    rows = [Row("pr-title", title, label=state, expected=target),
            Row("pr-field", f"{clean(p.get('headRefName', ''))} → {clean(p.get('baseRefName', ''))}", label="Branches"),
            Row("pr-field", profile(p.get("author")), label="Author"),
            Row("pr-review", review, label="Review"),
            Row("pr-field", f"{int(p.get('changedFiles') or 0) if type(p.get('changedFiles')) is int else 0} files", label="Changed files")]
    for field, sign, label in (("additions", "+", "Added"), ("deletions", "−", "Removed")):
        if type(p.get(field)) is int:
            rows.append(Row("pr-field", sign + str(p[field]), label=label))
    checks = p.get("statusCheckRollup")
    if isinstance(checks, list) and checks:
        buckets = {}
        for check in checks[:1000]:
            if not isinstance(check, dict):continue
            state = clean(check.get("conclusion") or check.get("state") or check.get("status") or "").upper()
            label = ("PASSED" if state=="SUCCESS" else "FAILED" if state in ("FAILURE","ERROR","TIMED_OUT","STARTUP_FAILURE","ACTION_REQUIRED")
                     else "SKIPPED" if state in ("SKIPPED","NEUTRAL") else "CANCELLED" if state in ("CANCELLED","STALE")
                     else "PENDING" if state in ("PENDING","QUEUED","IN_PROGRESS","REQUESTED","WAITING","EXPECTED") else "UNKNOWN")
            buckets.setdefault(label,[]).append(clean(check.get("name") or check.get("context") or "Unnamed check"))
        if buckets:
            rows.append(Row("group", "Checks"))
            for key in ("FAILED","PENDING","CANCELLED","PASSED","SKIPPED","UNKNOWN"):
                if key in buckets:
                    rows.append(Row("pr-check",f"{len(buckets[key])}  ·  "+", ".join(buckets[key][:4]),label=key))
    body = p.get("body")
    if isinstance(body, str) and body.strip():
        rows.append(Row("group", "Description"))
        rows.extend(Row("text", line) for line in input_text(body.encode("utf-8", "replace")).splitlines())
    if isinstance(p.get("latestReviews"), list):
        reviews = [item for item in p["latestReviews"] if isinstance(item, dict)]
        if reviews: rows.append(Row("group", "Latest reviews"))
        rows.extend(Row("pr-review", clean(item.get("state", "")).replace("_", " "),
                        label=profile(item.get("author"))) for item in reviews)
    return "pr", rows


def parse_paths(data):
    # Explicit mode: a path per line, or find -print0 for names with newlines.
    raw = data.split(b'\x00') if b'\x00' in data else data.split(b'\n')
    return 'paths', [Row('text', input_text(p).replace('\n','↵'), os.fsdecode(p))
                     for p in raw if p]


def human_status(data):
    groups={"Changes to be committed:":"Staged","Changes not staged for commit:":"Unstaged",
            "Unmerged paths:":"Conflict","Untracked files:":"Untracked","Ignored files:":"Ignored"}
    group=None
    rows=[]
    for line in input_text(data).splitlines():
        if line in groups:
            group=groups[line]
            continue
        if group and line.startswith("\t"):
            text=line.strip()
            prefix,sep,desc=text.partition(":")
            if sep and prefix in ("modified","new file","deleted","renamed","copied","typechange",
                                 "both modified","both added","both deleted","deleted by us","deleted by them","added by us","added by them"):
                code={"modified":"M","new file":"A","deleted":"D","renamed":"R","copied":"C","typechange":"T"}.get(prefix,"U")
                name=desc.strip()
                path=header_path(name.rsplit(" -> ",1)[-1] if code in ("R","C") else name)
                rows.append(Row("status",name,path,label=code,group=group))
                continue
            if group in ("Untracked","Ignored") and text:
                rows.append(Row("status",text,header_path(text),label="??" if group=="Untracked" else "!!",group=group))
                continue
        if line.startswith(("On branch ","HEAD detached ","HEAD (no branch)")):
            rows.append(Row("branch",line))
        elif line and not (group and line.startswith("  (")):rows.append(Row("text",line))
    return "status", rows


def auto_format(data):
    """Recognize common pipe output without executing or guessing the producer."""
    mode, raw = parse(data)
    if mode != "text" or not raw:return mode,raw
    sample=[row.text for row in raw[:256] if row.text]
    if not sample:return mode,raw
    first=sample[0]
    stat=parse_diff_stat(raw)
    if stat:return stat
    if re.match(r'^([*| /\\_.-]*)commit [0-9a-f]{7,64}(?: |$)',first):
        # A merge-only show may not have a unified patch.
        return parse_log(data)
    if re.match(r'^[*| /\\_.-]*[0-9a-f]{7,64} .+$',first) and all(
       re.match(r'^[*| /\\_.-]*(?:[0-9a-f]{7,64} .+)?$',line) for line in sample):
        return parse_log(data)
    if first.startswith(("On branch ","HEAD detached ","HEAD (no branch)","interactive rebase in progress","rebase in progress")):
        return human_status(data)
    if first.startswith("## ") and (len(sample)>1 or b"\0" in data):
        return parse_status(data)
    if re.match(r'^\{"type"\s*:\s*"(?:begin|match|summary)"',first):
        return parse_grep(data)
    if first.lstrip().startswith("{") and b'"headRefName"' in data and b'"reviewDecision"' in data:
        detected=parse_pr(data)
        if detected[1] and detected[1][0].kind=="pr-title":return detected
    # Patterned file:line:severity precedes generic file:line:match.
    if any(re.match(r'^.{1,4096}(?:\(\d+,\d+\)|:\d+(?::\d+)?):\s*(?:fatal error|error|warning|note|info)\b',line,re.I)
           for line in sample):
        detected=parse_diagnostics(data)
        if any(row.kind=="diagnostic" for row in detected[1]):return detected
    def path_matches(text):
        return len(text)<=1024 and jump(Row("text","",text),Path.cwd()) is not None
    if all(re.match(r'^.+:[1-9]\d{0,8}:',line) for line in sample):
        detected=parse_grep(data)
        if any(row.path and path_matches(row.path) for row in detected[1][:32]):return detected
    if data.endswith(b"\0") or (len(raw)<=256 and all(path_matches(line) for line in sample)):
        detected=parse_paths(data)
        if detected[1] and all(path_matches(row.path or "") for row in detected[1][:64]):return detected
    return mode,raw


def syntax_style(line, kind):
    """Lightweight code foreground, independent of the word-change background."""
    if kind not in ('context','plus','minus') or len(line) > 1024:
        return []
    tokens = re.finditer(r'(["\x27])(?:\\.|(?!\1).)*\1|//.*$|#.*$|\b(?:fn|def|let|const|var|return|class|if|else|import|from|true|false|null|None)\b', line)
    return [(m.start(),m.end(),'mint' if m[1] else 'muted' if m[0].startswith(('#','//')) else 'violet') for m in tokens]
