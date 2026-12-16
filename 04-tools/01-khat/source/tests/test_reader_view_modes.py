"""Packaged preview checks through the user CLI and a controlling terminal."""
import errno, fcntl, os, pty, select, shlex, shutil, struct, subprocess, tempfile, termios, time, unittest
from pathlib import Path

class ReaderViews(unittest.TestCase):
 def check_frame(self,command,needles,key=None,then=(),size=(28,190),absent=()):
  d=Path(os.environ['D']); root=d/'demo-multi'; exe=shlex.quote(str(d/'khat-preview'))
  master,slave=pty.openpty()
  fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",*size,0,0))
  def controlling():
   os.setsid();fcntl.ioctl(slave,termios.TIOCSCTTY,0)
  process=subprocess.Popen(['/bin/sh','-c',command.replace('@KHAT@',exe)],cwd=root,
     env=dict(os.environ,TERM='xterm-256color',TERM_PROGRAM='ghostty',KHAT_NO_GRAPHICS='1'),
     stdin=slave,stdout=slave,stderr=slave,preexec_fn=controlling)
  os.close(slave)
  def expect(wanted):
   data=b'';deadline=time.monotonic()+6
   while time.monotonic()<deadline and not all(item in data for item in wanted):
    if not select.select([master],[],[],.13)[0]:continue
    try:data+=os.read(master,65536)
    except OSError as err:
     if err.errno==errno.EIO:break
     raise
   self.assertTrue(all(item in data for item in wanted),(wanted,data[-1500:]))
   return data
  try:
   frame=expect(needles)
   for forbidden in absent:self.assertNotIn(forbidden,frame)
   if key is not None:os.write(master,key);expect(then)
   return frame
  finally:
   try:os.write(master,b'\x11')
   except OSError:pass
   end=time.monotonic()+2
   while process.poll() is None and time.monotonic()<end:
    if select.select([master],[],[],.1)[0]:
     try:os.read(master,65536)
     except OSError:break
   os.close(master)
   if process.poll() is None:process.kill()
   try:process.wait(timeout=3)
   except subprocess.TimeoutExpired:pass
 def test_rg_json(self):
  rg=shutil.which('rg')
  if not rg:self.skipTest('rg not installed')
  self.check_frame(shlex.quote(rg)+" --json -e 'updated' -e 'English' docs src | @KHAT@ khan --grep",
                  (b'Search results',b'matches in 2 files',b'docs/notes.md',b'src/view.py',b'updated'))
 def test_git_status(self):
  self.check_frame('git status --porcelain=v1 -z | @KHAT@ khan --status',
                  (b'Git status',b'Staged',b'docs/notes.md',b'src/view.py'))
 def test_git_log(self):
  self.check_frame('git --no-pager log --oneline --graph | @KHAT@ khan --log',
                  (b'Git history',b'commit',b'*'))
 def test_build(self):
  self.check_frame("printf '%s\n' 'src/view.py(3,4): error TS1234: Demo diagnostic' | @KHAT@ khan --diagnostics",
                  (b'Build diagnostics',b'1 error',b'3:4',b'ERROR',b'TS1234'),b'e',(b'Khat Negar',b'(3,4)'))
 def test_home_help(self):
  self.check_frame('@KHAT@',(b'Khat Home',b'Enter'),b'?',(b'Khat Nama',b'Khat Khan'))
  self.check_frame('@KHAT@',(b'Khat Home',b'Enter'),b's',(b'Default editor',b'Git and review',b'Settings'))

 def test_defaults_shell(self):
  with tempfile.TemporaryDirectory() as temp:
   cfg=Path(temp)/"preview.conf"
   cfg.write_text("git-status=on\ngit-log=on\nrg=on\nfind=on\nprintf=on\ncat=on\n")
   command="KHAT_SETTINGS_FILE="+shlex.quote(str(cfg))+" @KHAT@ settings --shell"
   self.check_frame(command,(b'Khat preview',),b'git status\r',(b'git status',b'Staged'))
   self.check_frame(command,(b'Khat preview',),b'git log --graph\r',(b'git log --graph',b'commit'))
   self.check_frame(command,(b'Khat preview',),b'rg -i -g "*.py" -e updated src\r',
                    (b'Search results',b'updated',b'ignore case',b'glob: *.py',b'matches in 1 file',b'src/view.py'))
   self.check_frame(command,(b'Khat preview',),b"find src -type f\r",(b'find src -type f',b'1 path',b'src/view.py'))
   self.check_frame(command,(b'Khat preview',),b'git log\r',(b'git log',b'commit'))
   self.check_frame(command,(b'Khat preview',),b"cat docs/notes.md; echo :done\r",(b"A short note in English",b":done",))
   self.check_frame(command,(b'Khat preview',),b"printf '%s' preview-raw | cat; echo :done\r",(b'preview-raw:done',))
   self.check_frame(command,(b'Khat preview',),b"printf '%s' preview-reader\r",(b'Khat Khan',b'preview-reader'))
 def test_pr_and_find_open(self):
  self.check_frame('@KHAT@ --demo-pr',(b'Pull request overview',b'CHANGES REQUESTED',b'demo-reviewer'))
  self.check_frame('find src -type f -print0 | @KHAT@ khan --paths',
                   (b'Files and folders',b'src/view.py'),b'\x1b[C',(b'Khat Negar',))
  self.check_frame("printf '%s\\0' docs | @KHAT@ khan --paths",
                   (b'Files and folders',b'docs'),b'\r',(b'Khat Gard',))
 def test_history_demo_merge(self):
  self.check_frame('@KHAT@ --demo-history',(b'git log --graph --all',b'Merge browse previews',b'commit'),
                   'و'.encode(),(b'Git details',b'Author:',b'Subject:'))
 def test_medium_log_and_details(self):
  self.check_frame('git --no-pager log | @KHAT@ khan --log',
                   (b'Git history',b'commit'),b'm',(b'Git details',b'Commit:',b'Author:',b'Date:',b'Subject:'))
if __name__=="__main__":unittest.main()
