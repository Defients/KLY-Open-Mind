"""Local synthetic cases. No game installation, external tools or network required."""
from __future__ import annotations
import contextlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib
import io
import os
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kly

D = """## LAB-D001 | ratified

- Date: 2026-12-01
- Decision: Choose square.
- Scope: Handout
- Why: Fits.
- By: Example owner
- Source: Example A
- Supersedes: none
"""
T = """## LAB-T001 | ready

- Title: Check icon
- Why: Readability
- Accept: Visible gap at size
- Needs: none
"""
B = """## LAB-B001 | observed

- Date: 2026-12-01
- File: samples/abc.txt
- SHA256: ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
- Parents: none
- Basis: Local sample
- Result: Identified
- Limits: Print unknown
"""

class Continuity(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.path = self.base / "Project with spaces"
        self.run_cli("init", self.path, "--id", "LAB", "--name", "Klÿ() ♦", "--full")
        self.check = ("check", self.path)
        self.brief = ("brief", self.path)
        self.root = ("--root", self.base)
    def run_cli(self, *args, expected=0):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            status = kly.main(list(map(str,args)))
        self.assertEqual(status,expected,buf.getvalue())
        return buf.getvalue()
    def put(self,name,text):
        (self.path/(name+".md")).write_text(text, encoding="utf-8")
    def state(self,key,val):
        p = self.path/"STATE.md"
        content = p.read_text(encoding="utf-8")
        self.assertIn(f"- {key}: none",content)
        self.put("STATE",content.replace(f"- {key}: none",f"- {key}: {val}"))
    def track(self):
        f = self.base/"samples/abc.txt"
        f.parent.mkdir()
        f.write_bytes(b"abc")
        self.put("BUILDS",B)
        self.state("Target","LAB-B001")
        return f
    def test_full_and_unicode(self):
        self.assertEqual(len(list(self.path.rglob("*.md"))),10)
        self.assertIn("Klÿ() ♦",kly.plain(self.path/"START-HERE.md"))
        self.run_cli(*self.check)
    def test_four_files(self):
        light = self.base/"light"
        self.run_cli("init",light,"--id","NP","--name","Test")
        self.assertEqual(len(list(light.iterdir())),4)
        self.assertIn("Records only",self.run_cli("brief",light))
    def test_existing_folder_preserved(self):
        self.put("STATE","mine")
        self.run_cli("init",self.path,"--id","LAB","--name","Demo",expected=2)
        self.assertEqual(kly.plain(self.path/"STATE.md"),"mine")
    def test_invalid_prefix(self):
        self.run_cli("init",self.base/"bad","--id","../","--name","Demo",expected=2)
        self.assertFalse((self.base/"bad").exists())
    def test_bad_field(self):
        self.put("BACKLOG",T.replace("- Why: Readability",""))
        self.assertIn("Why",self.run_cli(*self.check,expected=2))
    def test_duplicate_field(self):
        self.put("BACKLOG",T+"- Needs: none\n")
        self.assertIn("repeats",self.run_cli(*self.check,expected=2))
    def test_duplicate_id(self):
        self.put("BACKLOG",T+T)
        self.assertIn("Duplicate",self.run_cli(*self.check,expected=2))
    def test_wrong_project(self):
        self.put("BACKLOG",T.replace("LAB-","BAD-"))
        self.run_cli(*self.check,expected=2)
    def test_proposal_cannot_override(self):
        proposed = D.replace("D001","D002").replace("none","LAB-D001").replace("ratified","proposed").replace("square","circle")
        self.put("DECISIONS",D+proposed)
        self.state("Decisions","LAB-D001")
        out = self.run_cli(*self.brief)
        self.assertIn("square",out)
        self.assertNotIn("circle",out)
        self.put("DECISIONS",D+proposed.replace("proposed","ratified"))
        self.assertIn("active ratification",self.run_cli(*self.brief,expected=2))
    def test_ratified_successor(self):
        self.put("DECISIONS",D+D.replace("D001","D002").replace("none","LAB-D001"))
        self.state("Decisions","LAB-D002")
        self.run_cli(*self.check)
    def test_competing_successors(self):
        self.put("DECISIONS",D+"".join(D.replace("D001",x).replace("none","LAB-D001") for x in ("D002","D003")))
        self.assertIn("Two replacements",self.run_cli(*self.check,expected=2))
    def test_missing_approver(self):
        self.put("DECISIONS",D.replace("- By: Example owner\n",""))
        self.assertIn("approver",self.run_cli(*self.check,expected=2))
    def test_decision_cycle(self):
        self.put("DECISIONS",D.replace("none","LAB-D001"))
        self.assertIn("Cycle",self.run_cli(*self.check,expected=2))
    def test_incomplete_dependency(self):
        self.put("BACKLOG",T+T.replace("T001","T002").replace("none","LAB-T001"))
        self.assertIn("waiting",self.run_cli(*self.check,expected=2))
    def test_task_cycle(self):
        self.put("BACKLOG",T.replace("none","LAB-T001").replace("ready","backlog"))
        self.assertIn("Cycle",self.run_cli(*self.check,expected=2))
    def test_missing_proof_and_focused_closed(self):
        closed = T.replace("ready","complete")
        self.put("BACKLOG",closed)
        self.assertIn("Proof",self.run_cli(*self.check,expected=2))
        self.put("BACKLOG",closed+"- Proof: Printed sample\n")
        self.state("Focus","LAB-T001")
        self.run_cli(*self.check,expected=2)
    def test_blocked(self):
        self.put("BACKLOG",T.replace("ready","blocked"))
        self.assertIn("Unblock",self.run_cli(*self.check,expected=2))
        self.put("BACKLOG",T.replace("ready","blocked")+"- Unblock: Need printer\n")
        self.state("Focus","LAB-T001")
        self.assertIn("Need printer",self.run_cli(*self.brief))
    def test_no_root_marks_unchecked(self):
        self.track()
        self.assertIn("UNCHECKED",self.run_cli(*self.brief))
    def test_id_and_verify(self):
        f=self.track()
        self.assertEqual(self.run_cli("identify",f).strip(),hashlib.sha256(b"abc").hexdigest())
        self.assertIn("Matched 1",self.run_cli(*self.check,*self.root))
    def test_drift_blocks_brief(self):
        self.track().write_bytes(b"abd")
        out=self.run_cli(*self.brief,*self.root,expected=2)
        self.assertIn("DRIFT",out)
        self.assertNotIn("Goal:",out)
    def test_supporting_input_drift(self):
        self.track()
        (self.base/"samples/def.txt").write_bytes(b"xyz")
        self.put("BUILDS",B+B.replace("B001","B002").replace("abc.txt","def.txt"))
        self.state("Watch","LAB-B002")
        self.assertIn("DRIFT LAB-B002",self.run_cli(*self.check,*self.root,expected=2))
    def test_missing_file(self):
        self.track().unlink()
        self.run_cli(*self.check,*self.root,expected=2)
    def test_report_only(self):
        self.track()
        self.put("BUILDS",B.replace("observed","reported"))
        self.assertIn("observed",self.run_cli(*self.check,expected=2))
    def test_bad_paths(self):
        for bad in ("../abc","/abc","../x","D:/abc","abc/../abc",r"a\b","CON.txt","a:stream"):
            with self.subTest(bad=bad):
                self.put("BUILDS",B.replace("samples/abc.txt",bad))
                self.assertIn("safe relative",self.run_cli(*self.check,expected=2))
    def test_cycle_builds(self):
        self.put("BUILDS",B.replace("none","LAB-B001"))
        self.assertIn("Cycle",self.run_cli(*self.check,expected=2))
    def test_read_only(self):
        self.track()
        def snapshot():
            return {str(p):p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        first=snapshot()
        self.run_cli(*self.brief,*self.root)
        self.assertEqual(first,snapshot())
    def test_examples(self):
        for name in ("Ferry","Zine"):
            self.run_cli("brief",kly.BASE/"examples"/name)
    def test_registry(self):
        codex=kly.plain(kly.BASE/"CODEX.md")
        for n,glyph in enumerate(["+","~","♦","¿","-","♥","◬","≛","%","//","∞"],start=1):
            self.assertIn(f"| {n:02} | **Klÿ({glyph})**",codex)
        self.assertIn("**provisional**",codex)
        self.assertIn("Klÿ(!)",codex)

if __name__=="__main__":
    unittest.main()
