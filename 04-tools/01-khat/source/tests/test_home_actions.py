"""Home layout and bilingual shortcuts through the shipped preview entry."""
import os, re, unittest
from pathlib import Path
import sys
from unittest.mock import patch
from test_reader_view_modes import ReaderViews
sys.path.insert(0,str(Path(os.environ["D"])/"runtime/libexec"))
import khat_ui

class HomeActions(unittest.TestCase):
 def test_equal_spacing_and_accent_colors(self):
  app=khat_ui.UI("landing",Path.cwd())
  for terminal_lines in (12,16,21,28,40):
   app.old_size=os.terminal_size((115,terminal_lines))
   frames=[]
   for chosen in (2,3,4):
    app.option=chosen
    with patch.object(khat_ui,"send",side_effect=frames.append):app.draw()
    primary=app.landing_hits[::2] if terminal_lines>=21 else app.landing_hits
    ys=[hit[1] for hit in primary]
    self.assertEqual(len(ys),5)
    self.assertEqual(len(set(b-a for a,b in zip(ys,ys[1:]))),1)
    self.assertLess(ys[-1],terminal_lines-1)
   self.assertNotEqual(frames[1],frames[2])
   quit_color="38;2;169;35;65" if khat_ui.BAR.startswith("48;2;204") else "38;2;243;139;168"
   self.assertIn(quit_color,frames[2])
   self.assertNotIn(quit_color,frames[1])

 def test_entry_point_shortcuts(self):
  harness=ReaderViews()
  for key in ("s","س"):
   harness.check_frame("@KHAT@",(b"Khat Home",b"Enter"),key.encode(),(b"Settings",b"Default editor"))
  for key in ("?","؟"):
   harness.check_frame("@KHAT@",(b"Khat Home",b"Enter"),key.encode(),
       (b"Home shortcuts",b"Read command output easier",b"RTL Support",b"brew install --cask ghostty"))
  for key in ("q","ض","ق"):
   harness.check_frame("@KHAT@",(b"Khat Home",b"Enter"),key.encode(),(b"\x1b[?1049l",))

 def test_arrows_and_enter_to_help(self):
  ReaderViews().check_frame("@KHAT@",(b"Khat Home",b"Enter"),b"\x1b[B\x1b[B\r",(b"Home shortcuts",))

if __name__=="__main__":unittest.main()
