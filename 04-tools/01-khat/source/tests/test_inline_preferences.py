"""Preferences round trip through the real preview and a disposable config."""
import os, shlex, subprocess, tempfile, unittest
from pathlib import Path
from test_reader_view_modes import ReaderViews

class InlinePreferences(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name)
  self.config=self.root/"settings.conf"
  self.exe=Path(os.environ["D"])/"khat-preview"
  self.prefix="KHAT_SETTINGS_FILE="+shlex.quote(str(self.config))+" @KHAT@"
  self.env=dict(os.environ,KHAT_SETTINGS_FILE=str(self.config))
  self.view=ReaderViews()

 def call(self,*args,check=True):
  return subprocess.run([self.exe,"settings",*args],env=self.env,check=check,
                        capture_output=True,text=True)

 def test_inline_cli_persists_and_rejects_bad_values(self):
  self.assertEqual(self.call("--get","git-status").stdout.strip(),"off")
  self.assertEqual(self.call("git-status=on").stdout.strip(),"git-status=on")
  self.assertEqual(self.call("--get","git-status").stdout.strip(),"on")
  self.assertNotEqual(self.call("git-status=maybe",check=False).returncode,0)
  self.view.check_frame(self.prefix+" settings --shell",(b"Khat preview",),b"git status\r",
                        (b"Khat Khan",b"Staged"))
  self.assertEqual(self.call("git-status=off").stdout.strip(),"git-status=off")

 def test_inline_menu_and_real_git_editor(self):
  self.view.check_frame(self.prefix+" settings --inline --plain",(b"Toggle a number",b"[off]"),
                        b"1\r",(b"Saved editor=on",))
  self.assertEqual(self.call("--get","editor").stdout.strip(),"on")
  cfg=self.root/"git example.cfg"
  cfg.write_text("[core]\n\teditor = vi\n")
  key=("git config --file "+shlex.quote(str(cfg))+" --edit\r").encode()
  self.view.check_frame(self.prefix+" settings --shell",(b"Khat preview",),key,
                        (b"Khat Negar",b"git example.cfg"))
  self.assertEqual(cfg.read_text(),"[core]\n\teditor = vi\n")

 def test_ordinary_inline_arrows_work_and_do_not_switch_screen(self):
  self.view.check_frame(self.prefix+" settings --inline",(b"Up/Down Move",b"[off]"),
                        b"\x1b[B ",(b"Saved git-diff=on",))
  self.assertEqual(self.call("--get","git-diff").stdout.strip(),"on")
  self.view.check_frame(self.prefix+" settings --inline",(b"Up/Down Move",b"[on ]"),
                        b"\x1bOB\r",(b"Saved git-diff=off",))
  self.assertEqual(self.call("--get","git-diff").stdout.strip(),"off")

 def test_normal_screen_and_tty_restore_across_terminfo(self):
  import fcntl, pty, select, struct, termios, time
  for term in ("xterm-256color","screen-256color","vt100"):
   with self.subTest(term=term):
    master,slave=pty.openpty()
    fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack("HHHH",16,75,0,0))
    before=termios.tcgetattr(slave)
    proc=subprocess.Popen([self.exe,"settings","--inline"],
       stdin=slave,stdout=slave,stderr=slave,env=dict(self.env,TERM=term,PYTHONIOENCODING="utf-8"))
    try:
     data=b""
     def until(token):
      nonlocal data
      end=time.monotonic()+3
      while token not in data and time.monotonic()<end:
       if select.select([master],[],[],.15)[0]:data+=os.read(master,65536)
      self.assertIn(token,data)
     until(b"Up/Down Move")
     header=data.index(b"Khat Settings | Khat shell preferences")
     rule=data.index(b"-"*40,header)
     list_start=data.index(b"Use Khat Negar",rule)
     rule_after=data.index(b"-"*40,list_start)
     self.assertLess(rule_after,data.index(b"Up/Down Move"))
     os.write(master,b"\x1b[B ")
     until(b"Saved git-diff=")
     until(("+" if term=="vt100" else "┘").encode())
     os.write(master,b"q")
     self.assertEqual(proc.wait(timeout=3),0)
     # Darwin may mark input PENDIN on the canonical-mode transition.
     after=termios.tcgetattr(slave)
     transient=getattr(termios,"PENDIN",0)
     after[3] &= ~transient
     before[3] &= ~transient
     self.assertEqual(after,before)
     self.assertNotIn(b"\x1b[?1049",data)
     self.assertNotIn(b"$<",data)
    finally:
     if proc.poll() is None:proc.terminate();proc.wait(timeout=3)
     os.close(master);os.close(slave)

 def test_dumb_terminal_falls_back_to_numbers(self):
  self.view.check_frame("TERM=dumb "+self.prefix+" settings --inline",(b"Toggle a number",b"[off]"),
                        b"1\r",(b"Saved editor=on",))
  self.assertEqual(self.call("--get","editor").stdout.strip(),"on")

 def test_graphical_toggle_roundtrip(self):
  self.view.check_frame(self.prefix+" settings",(b"Default editor",b"[OFF]"),b" ",(b"[ON]",))
  self.assertIn("editor=on",self.config.read_text())
  self.view.check_frame(self.prefix+" settings",(b"Default editor",b"[ON]"),b" ",(b"[OFF]",))
  self.assertEqual(self.call("--get","editor").stdout.strip(),"off")

 def test_help_visual_contract(self):
  help_text=subprocess.check_output([self.exe,"--help"],text=True)
  self.assertIn("KHAT GARD : Browse files and folders.",help_text)
  self.assertIn("> git diff | khat khan",help_text)
  self.assertIn("* Unknown formats are shown as text.",help_text)
  section=help_text.split("SETTINGS\n",1)[1].split("\nKEYS",1)[0].splitlines()
  self.assertEqual([x for x in section if x.startswith(">")],
                   ["> khat settings              Open local preferences",
                    "> khat settings --inline     Change preferences in the current terminal"])
  startup=help_text.split("REQUIREMENTS\n",1)[1]
  self.assertTrue(all(line.startswith(" - ") for line in startup.splitlines()
                      if line and not line.startswith("-") and line!="RECOMMENDED SETUP"))
  self.assertNotIn("--shell",help_text)
  framed=[x for x in help_text.splitlines() if x.startswith(("  ┌","  │","  └"))]
  self.assertTrue(framed and len(set(map(len,framed)))==1)

if __name__=="__main__":unittest.main()
