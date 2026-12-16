"""Small reader ribbons and producer-aware empty views in a real PTY."""
import re, shlex, unittest
from test_reader_view_modes import ReaderViews

class NarrowEmpty(unittest.TestCase):
 def test_narrow_preserves_filename_and_counts(self):
  name="src/long_component_here/another_long_component_here/view.py"
  diff=(f"diff --git a/{name} b/{name}\n--- a/{name}\n+++ b/{name}\n"
        "@@ -1 +1 @@\n-old\n+new\n")
  raw=ReaderViews().check_frame("printf '%s' "+shlex.quote(diff)+" | @KHAT@ khan",
          ("src/…/view.py".encode(),b"+1","−1".encode(),b"Quit"),size=(24,40))
  ribbon=raw.split(b"\x1b[2;3H",1)[1].split(b"\x1b[3;",1)[0]
  self.assertIn(b"view.py",ribbon)
  self.assertIn(b"+1",ribbon)
  self.assertIn("−1".encode(),ribbon)
  self.assertEqual(raw.count("›".encode()),1)

 def test_empty_views_have_no_percentage_or_phantom_selection(self):
  for spelling,expected in (("--command 'git diff'",b"No changes"),
     ("--command 'rg missing src'",b"No matches"),("--grep",b"No matches"),
     ("--paths",b"No paths found"),("--status",b"No worktree changes"),
     ("--diagnostics",b"No diagnostics to show"),("",b"No output")):
   with self.subTest(spelling=spelling):
    ReaderViews().check_frame("printf '' | @KHAT@ khan "+spelling,
                 (expected,b"Quit"),absent=(b"100%","›".encode()))

 def test_grep_ribbon_still_shows_query_and_filters(self):
  ReaderViews().check_frame("rg --json -i -g '*.py' -e updated src | @KHAT@ khan "
                            "--command \"rg -i -g '*.py' -e updated src\"",
        (b"Search results  /  updated",b"ignore case",b"glob: *.py",b"src/view.py"))

if __name__=="__main__":unittest.main()
