"""Black-box checks against fresh copies of the public fixtures."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO=Path(__file__).resolve().parents[1]

class PublicRelease(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.f=Path(temp.name)/"Ferry copy"
        shutil.copytree(REPO/"examples"/"Ferry",self.f)
    def edit(self,file,old,new):
        p=self.f/file
        data=p.read_text(encoding="utf-8")
        self.assertIn(old,data)
        p.write_text(data.replace(old,new),encoding="utf-8",newline="\n")
    def call(self,expected=0):
        r=subprocess.run([sys.executable,"-B",str(REPO/"kly.py"),"brief",str(self.f),"--root",str(self.f)],
                         cwd=self.f,encoding="utf-8",capture_output=True)
        self.assertEqual(r.returncode,expected,r.stderr)
        if expected:
            self.assertFalse(r.stdout)
        return r.stderr if expected else r.stdout
    def test_handoff_does_not_promote_idea(self):
        result=self.call()
        self.assertIn("No narrator.",result)
        self.assertNotIn("Let the ferryman narrate.",result)
        self.assertIn("Matched 2",result)
    def test_actual_script_semantics(self):
        cue="NARRATOR:"
        self.assertNotIn(cue,(self.f/"scripts/draft-1.txt").read_text(encoding="utf-8"))
        self.assertTrue((self.f/"scripts/draft-2.txt").read_text(encoding="utf-8").startswith(cue))
    def test_changed_current(self):
        self.edit("scripts/draft-2.txt","six","ten")
        self.assertIn("DRIFT SEA-B002",self.call(2))
    def test_changed_reference(self):
        self.edit("scripts/draft-1.txt","bell","phone")
        self.assertIn("DRIFT SEA-B001",self.call(2))
    def test_placeholder_owner(self):
        self.edit("DECISIONS.md","By: Fictional director","By: TBD")
        self.assertIn("approver",self.call(2))
    def test_placeholder_check(self):
        self.edit("BACKLOG.md","Proof: Read scripts/draft-1.txt. Its three lines contain a sound cue and dialogue from the passenger and clerk only.","Proof: Pending.")
        self.assertIn("requires Proof",self.call(2))
    def test_wrong_focus_version(self):
        self.edit("STATE.md","Target: SEA-B002","Target: none")
        self.assertIn("BuiltOn",self.call(2))
    def test_short_instructions_fit(self):
        self.assertLessEqual(len((REPO/"prompts/Custom-Instructions.txt").read_text(encoding="utf-8").encode("utf-16-le"))//2,1500)
    def test_stable_registry(self):
        public=(REPO/"CODEX.md").read_text(encoding="utf-8")
        prompt=(REPO/"prompts/Full.txt").read_text(encoding="utf-8")
        for key in ["+","~","♦","¿","-","♥","◬","≛","%","//","∞","⌁","!"]:
            self.assertIn(f"Klÿ({key})",public)
            self.assertIn(f"Klÿ({key})",prompt)
        for key in "ABCDE":
            self.assertIn(f"V4-{key}",public)
        self.assertIn("provisional",prompt)
        self.assertIn("DJKlÿz",prompt)
