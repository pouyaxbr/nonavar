"""Pipe-first preview fixtures and isolated default test."""
import os, shlex, shutil, subprocess, tempfile, unittest
from pathlib import Path
from test_reader_view_modes import ReaderViews

class PipelinePreview(unittest.TestCase):
 def test_plain_pipelines(self):
  view=ReaderViews()
  view.check_frame("git diff --cached | @KHAT@ khan",(b"Git diff",b"docs/notes.md"))
  view.check_frame("git show | @KHAT@ khan",(b"Git diff",),b"m",(b"Git details",b"Commit:"))
  view.check_frame("git log | @KHAT@ khan",(b"Git history",b"commit"),b"m",(b"Git details",b"Commit:"))
  view.check_frame("git status | @KHAT@ khan",(b"Git status",b"Staged",b"docs/notes.md"))
  view.check_frame("find docs src -type f | @KHAT@ khan",(b"Files and folders",b"src/view.py"))
  if shutil.which("rg"):
   view.check_frame("rg -n updated src | @KHAT@ khan",(b"Search results",b"src/view.py"))
  view.check_frame("printf 'plain output\\n' | @KHAT@ khan",(b"Command output",b"plain output"))
 def test_graph_medium(self):
  path=Path(os.environ["D"])/"demo-history"
  ReaderViews().check_frame("cd "+shlex.quote(str(path))+"; git log --graph --all | @KHAT@ khan",
                      (b"Git history",b"Merge browse previews"),b"m",(b"Git details",b"Commit:"))
 def test_shell_off_and_demo(self):
  with tempfile.TemporaryDirectory() as temp:
   path=Path(temp)/"khat.conf"; original="git-status=off\n"
   path.write_text(original)
   common="KHAT_SETTINGS_FILE="+shlex.quote(str(path))+" @KHAT@ settings --shell"
   view=ReaderViews()
   view.check_frame(common,(b"Reader is off",b"Khat preview"))
   view.check_frame(common+" --demo",(b"Reader demo",b"Khat preview"),b"git status\r",(b"Staged",b"docs/notes.md"))
   self.assertEqual(path.read_text(),original)
 def test_bare_hint_and_raw_forward(self):
  ReaderViews().check_frame("@KHAT@ khan",(b"git diff | khat khan",))
  exact=b"\xff\x1b[31mred\x00"
  result=subprocess.run([str(Path(os.environ["D"])/"khat-preview"),"khan"],input=exact,capture_output=True,check=True)
  self.assertEqual(result.stdout,exact)

if __name__=="__main__":unittest.main()
