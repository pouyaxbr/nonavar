"""Structured reader format regression tests."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from khat_reader import parse, parse_commit_metadata, parse_diagnostics, parse_grep, parse_log, parse_status


class FormatTests(unittest.TestCase):
    def test_rg_json_unicode_byte_ranges_and_legacy(self):
        line='اول hello آخر\n'
        event={'type':'match','data':{'path':{'text':'a: b.txt'},'lines':{'text':line},'line_number':13,
                 'submatches':[{'start':len('اول '.encode()),'end':len('اول hello'.encode())}]}}
        row=parse_grep(json.dumps(event).encode())[1][0]
        self.assertEqual((row.path,row.new,row.column,row.marks),('a: b.txt',13,5,((4,9),)))
        self.assertEqual(parse_grep(b'plain.txt:2:sample')[1][0].text,'sample')

    def test_status_rename_and_both_stages(self):
        rows=parse_status(b'R  new name\x00old name\x00MM a file\x00?? xyz\x00')[1]
        self.assertEqual([r.group for r in rows],['Staged','Staged','Unstaged','Untracked'])
        self.assertEqual((rows[0].path,rows[0].text),('new name','old name → new name'))

    def test_log_keeps_graph_without_using_as_a_path(self):
        row=parse_log(b'* 09be123 (HEAD -> main) Update tests')[1][0]
        self.assertEqual((row.group,row.label,row.text,row.path),('* ','09be123','(HEAD -> main) Update tests',None))

    def test_diagnostics(self):
        rows=parse_diagnostics(b'src/file.ts(29,31): error TS1234: message\nsrc/a.cpp:10:2: warning: test\nraw output')[1]
        self.assertEqual([(r.kind,r.column,r.severity) for r in rows],
                         [('diagnostic',31,'error'),('diagnostic',2,'warning'),('text',None,None)])

    def test_git_show_metadata(self):
        sample=b'commit abcd\nAuthor: Example\nDate: now\n\n    Subject\n\ndiff --git a/x b/x\n'
        self.assertEqual(parse_commit_metadata(parse(sample)[1]),
                         {'commit':'abcd','author':'Example','date':'now','subject':'Subject'})


if __name__=='__main__':unittest.main()
