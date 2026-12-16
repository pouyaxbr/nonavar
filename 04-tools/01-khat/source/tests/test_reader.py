"""Model tests plus a real CLI pipeline in a fresh controlling PTY."""
import errno
import fcntl
import os
from pathlib import Path
import pty
import select
import shlex
import struct
import subprocess
import sys
import tempfile
import termios
import time
import unittest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SOURCE))
from khat_reader import LIMIT, Row, header_path, input_text, jump, parse, parse_grep, parse_paths, read_stream
from khat_ui import _visual

class ReaderTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.env=dict(os.environ, HOME=str(self.root), TERM='xterm-256color',
                      TERM_PROGRAM='ghostty', KHAT_NO_GRAPHICS='1', KHAT_NATIVE_BIDI='0',
                      XDG_CONFIG_HOME=str(self.root/'config'), MICRO_RTL_CONFIG_HOME=str(self.root/'editor-config'),
                      GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_SYSTEM=os.devnull)
        self.git('init','-q')
        self.name='فایل test.py'
        path=self.root/self.name
        path.write_text('from sys import argv\n# سلام پویا\nprint("before")\n')
        self.git('add','--',self.name)
        path.write_text('from sys import argv\n# سلام دنیا\nprint("after")\n')
        self.diff=self.git('diff','--no-ext-diff','--no-color')
    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,env=self.env)
    def test_real_git_diff(self):
        mode,rows=parse(self.diff)
        self.assertEqual(mode,'diff')
        row=next(r for r in rows if r.kind=='plus' and 'دنیا' in r.text)
        self.assertEqual(row.path,self.name)
        self.assertEqual(row.new,2)
        self.assertIn('دنیا',[row.text[l:r] for l,r in row.marks])
        mapped=_visual(row.text,True)
        lo,hi=row.marks[0]
        self.assertEqual(sorted(i for i,_ in mapped if lo<=i<hi),list(range(lo,hi)))
        self.assertEqual(jump(row,self.root),(self.root/self.name,2))
    def test_mixed_and_unsupported_input(self):
        self.assertEqual(parse(b'notes\n--- plain prose\n')[0],'text')
        self.assertEqual(parse(b'diff --cc f\n@@@ -1 -1 +1 @@@\n++data\n')[0],'text')
        self.assertEqual(parse(b'diff --git a/x b/x\nBinary files a/x and b/x differ\n')[1][-1].text,
                         'Binary files a/x and b/x differ')
        self.assertEqual(input_text(b'\x1b[31mred\x1b[0m\x1b]8;;https://example.test\x07link\x1b]8;;\x07'),
                         'redlink')
        self.assertNotIn('\x1b',input_text(b'abc\x1b]52;bad'))
    def test_rename_and_literals_and_unmatched(self):
        p=b'diff --git a/old b/new\n--- a/old\n+++ b/new\n@@ -3,1 +7,2 @@\n-standalone\n+++ literal payload\n+one more\n'
        _,rows=parse(p)
        changes=[r for r in rows if r.kind=='plus']
        self.assertEqual([(r.new,r.path) for r in changes],[(7,'new'),(8,'new')])
        self.assertEqual(changes[0].text,'++ literal payload')
        self.assertFalse(changes[0].marks)
        self.assertEqual(header_path('b/with space '),'b/with space ')
    def test_targets(self):
        (self.root/'folder').mkdir()
        (self.root/'external').symlink_to('/etc/passwd')
        self.assertIsNone(jump(Row('text','x','../other'),self.root))
        self.assertIsNone(jump(Row('text','x','external'),self.root))
        self.assertIsNone(jump(Row('text','x','/etc/passwd'),self.root))
        self.assertEqual(jump(parse_paths(b'folder/\n')[1][0],self.root),(self.root/'folder',1))
        match=parse_grep(f'{self.name}:2:سلام\n'.encode())[1][0]
        self.assertEqual(jump(match,self.root),(self.root/self.name,2))
        named=self.root/'with\nnewline'; named.touch()
        self.assertEqual(jump(parse_paths(b'with\nnewline\0')[1][0],self.root),(named,1))
    def test_limit(self):
        import io
        with self.assertRaises(ValueError):
            read_stream(io.BytesIO(b'x'*(LIMIT+1)))
    def test_cli_pipeline_interactive(self):
        # Optional packaged launcher does the full real editor handoff.
        packaged=os.environ.get("KHAT_TEST_PACKAGE")
        launcher=Path(packaged) if packaged else SOURCE/"khat"
        env=dict(self.env)
        # Default test uses a stub to verify exact leaf argv.
        if not packaged:env["KHAT_RAW"]=str(self.root/"editor")
        raw=self.root/'editor'
        receipt=self.root/'receipt'
        raw.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > '+shlex.quote(str(receipt))+'\n')
        raw.chmod(0o700)
        command = 'git diff --no-ext-diff --no-color | '+shlex.quote(str(launcher))+' khan'
        if packaged and os.environ.get('KHAT_TEST_PAGER'):
            pager = launcher.parent.parent/'share'/'khat-git-pager.config'
            command = 'git -c include.path='+shlex.quote(str(pager))+' diff --no-ext-diff'
            env['PATH']=str(launcher.parent)+os.pathsep+env['PATH']
            env.pop('GIT_PAGER',None)
            piped=subprocess.check_output(
                ['git','-c',f'include.path={pager}','diff','--no-ext-diff'],
                env=env,cwd=self.root)
            self.assertEqual(piped,self.diff)
        pid,fd=pty.fork()
        if pid==0:
            try:
                os.chdir(self.root)
                os.execve('/bin/sh',['sh','-c',command],env)
            finally:
                os._exit(127)
        def wait_for(needle):
            data=b''
            end=time.monotonic()+6
            while needle not in data and time.monotonic()<end:
                if select.select([fd],[],[],.1)[0]:
                    try:data+=os.read(fd,65536)
                    except OSError as e:
                        if e.errno==errno.EIO:break
                        raise
            self.assertIn(needle,data)
            return data
        try:
            fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',24,68,0,0))
            data=wait_for(b'+++')
            self.assertIn(b'Git diff',data)
            _, rows = parse(self.diff)
            target = next(i for i,row in enumerate(rows) if row.kind=='plus' and row.new==2)
            os.write(fd,b'\x1b[B'*target)
            os.write(fd,b'\r')
            self.assertNotIn(b'\x1b[?1049l',wait_for(b'Git diff'))
            os.write(fd,b'e')
            if packaged:
                wait_for(b'\x1b[7m# ')
                os.write(fd,b'Z\x13')
                deadline=time.monotonic()+4
                while time.monotonic()<deadline:
                    if (self.root/self.name).read_text().splitlines()[1]=='Z':break
                    time.sleep(.025)
                self.assertEqual((self.root/self.name).read_text().splitlines(),
                    ['from sys import argv','Z','print("after")'])
                os.write(fd,b'\x11')
                wait_for(b'Git diff')
            else:
                deadline=time.monotonic()+5
                while not receipt.exists() and time.monotonic()<deadline: time.sleep(.025)
                self.assertEqual(receipt.read_text().splitlines(),[str(self.root/self.name),'+2'])
            time.sleep(.15)
            os.write(fd,b'q')
            end=time.monotonic()+4
            while time.monotonic()<end:
                done,status=os.waitpid(pid,os.WNOHANG)
                if done:
                    pid=0
                    self.assertEqual(os.waitstatus_to_exitcode(status),0)
                    break
                time.sleep(.025)
            self.assertEqual(pid,0)
        finally:
            os.close(fd)
            if pid:
                try:os.kill(pid,9)
                except ProcessLookupError:pass
                os.waitpid(pid,0)

    def test_pager_show_and_markdown_preview(self):
        packaged=os.environ.get('KHAT_TEST_PACKAGE')
        if not packaged:
            self.skipTest("requires staged Khat package")
        launcher=Path(packaged)
        config=launcher.parent.parent/'share'/'khat-git-pager.config'
        self.git('-c','user.name=Khat fixture','-c','user.email=khat@example.test',
                 'commit','-qm','Baseline')
        md=self.root/'safe.md'
        md.write_text('# Preview sentinel\n\nRead the changed line.\n')
        self.git('add','--','safe.md')
        self.git('-c','user.name=Khat fixture','-c','user.email=khat@example.test',
                 'commit','-qm','Markdown preview fixture')
        raw=self.git('show','--format=short','--no-ext-diff')
        rows=parse(raw)[1]
        idx=next(i for i,row in enumerate(rows) if row.kind=='plus' and row.new==3)
        env=dict(self.env,PATH=str(launcher.parent)+os.pathsep+self.env["PATH"])
        env.pop('GIT_PAGER',None)
        pid,fd=pty.fork()
        if not pid:
            try:
                os.chdir(self.root)
                os.execve('/usr/bin/git',['git','-c',f'include.path={config}','show',
                                         '--format=short','--no-ext-diff'],env)
            finally:os._exit(127)
        def expect(needle):
            data=b''
            deadline=time.monotonic()+6
            while needle not in data and time.monotonic()<deadline:
                if select.select([fd],[],[],.1)[0]:
                    try:data+=os.read(fd,65536)
                    except OSError as err:
                        if err.errno==errno.EIO:break
                        raise
            self.assertIn(needle,data[-5000:])
        try:
            fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',25,115,0,0))
            expect(b'Git diff')
            os.write(fd,b'\x1b[B'*idx+b'e')
            expect(b'Ctrl+]')
            os.write(fd,b'\x1d')
            # The editor's own shortcut opens Nama. The reader does not insert
            # a second viewing step and isn't popped out by this shortcut.
            expect(b'Preview sentinel')
            os.write(fd,b'e')
            expect(b'Ctrl+]')
            os.write(fd,b'\x11')
            expect(b'Git diff')
            time.sleep(.15)
            os.write(fd,b'q')
            end=time.monotonic()+4
            while time.monotonic()<end:
                exited,status=os.waitpid(pid,os.WNOHANG)
                if exited:
                    pid=0
                    self.assertEqual(os.waitstatus_to_exitcode(status),0)
                    break
                time.sleep(.025)
            self.assertEqual(pid,0)
        finally:
            os.close(fd)
            if pid:
                try:os.kill(pid,9)
                except ProcessLookupError:pass
                os.waitpid(pid,0)

if __name__=='__main__':unittest.main()
