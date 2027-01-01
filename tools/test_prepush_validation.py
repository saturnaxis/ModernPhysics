import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import prepush_validation as p
from chapter_certification import canonical


class Prepush(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root/"tools").mkdir()
        for name in ("preflight_suites.json", "browser_suites.json"):
            shutil.copyfile(Path(__file__).with_name(name), self.root/"tools"/name)
        for name in p.NOTEBOOKS:
            path = self.root/name
            path.parent.mkdir()
            path.write_text(json.dumps({"cells":[{"cell_type":"markdown", "source":["# Heading\n","Old text."]}],
                                        "metadata":{}, "nbformat":4, "nbformat_minor":5}))
        for name in p.STATIC_LOCAL | p.FIGURES:
            path = self.root/name
            path.parent.mkdir(exist_ok=True)
            path.write_text("original")
        (self.root/"_static/custom.css").write_text("original")
        (self.root/"Design").mkdir()
        (self.root/"Design/CHANGELOG.md").write_text("original")
        (self.root/".gitignore").write_text("_build/\n")
        p.git(self.root,"init","-q")
        p.git(self.root,"config","user.email","fixture@example.invalid")
        p.git(self.root,"config","user.name","Fixture")
        p.git(self.root,"add",".")
        p.git(self.root,"commit","-qm","base")
        self.base = p.git(self.root,"rev-parse","HEAD").decode().strip()

    def change(self, name, text="updated"):
        (self.root/name).write_text(text)
        p.git(self.root,"add","--",name)

    def notebook(self, chapter, old="Old text.", new="New text."):
        path = next(name for name,n in p.NOTEBOOKS.items() if n == chapter)
        self.change(path,(self.root/path).read_text().replace(old,new))

    def plan(self):
        return p.staged_plan(self.root,self.base)

    def commit(self):
        p.git(self.root,"commit","-qm","change")

    def browser(self, plan):
        return plan["selection"]["browser"]

    def full(self, plan):
        self.assertEqual(plan["mode"],"comprehensive")
        self.assertEqual(self.browser(plan),list(range(1,21)))
        self.assertEqual(sum(len(plan["commands"][k]) for k in ("source","scientific","rendered","browser")),80)

    def test_chapter_four(self):
        self.notebook(4)
        plan = self.plan()
        self.assertEqual(plan["chapters"],[4])
        self.assertEqual(self.browser(plan),[2,*range(4,21)])
        self.assertNotIn(1,self.browser(plan))
        self.assertNotIn(3,self.browser(plan))
        browser = plan["commands"]["browser"]
        self.assertEqual(browser[0][-2:],["--chapter","4"])
        self.assertEqual(browser[-1][-2:],["--chapter","4"])

    def test_plain_prose_reading_only(self):
        path=next(name for name,n in p.NOTEBOOKS.items() if n==4)
        original=json.loads((self.root/path).read_text())
        original["cells"].append({"cell_type":"markdown","source":["Ordinary paragraph."]})
        self.change(path,json.dumps(original))
        self.commit()
        self.base=p.git(self.root,"rev-parse","HEAD").decode().strip()
        self.change(path,json.dumps(original).replace("Ordinary paragraph.","Updated paragraph."))
        self.assertEqual(self.browser(self.plan()),[20])

    def test_chapter_three(self):
        self.notebook(3)
        plan = self.plan()
        self.assertEqual(self.browser(plan),[1,2,3,20])
        self.assertEqual(plan["commands"]["browser"][-1][-2:],["--chapter","3"])

    def test_other_chapter(self):
        self.notebook(5)
        plan = self.plan()
        self.assertEqual(self.browser(plan),[20])
        self.assertEqual(plan["commands"]["browser"][0][-2:],["--chapter","5"])

    def test_multiple_chapters(self):
        self.notebook(3)
        self.notebook(5)
        plan = self.plan()
        self.assertEqual(plan["chapters"],[3,5])
        self.assertEqual(plan["commands"]["browser"][-1][-4:],["--chapter","3","--chapter","5"])

    def test_rutherford(self):
        self.change("_static/rutherford-interactive.html")
        self.assertEqual(self.browser(self.plan()),[4,17,18,19])

    def test_detector(self):
        self.change("_static/rutherford-detector-interactive.html")
        self.assertEqual(self.browser(self.plan()),[4,5,6])

    def test_moseley(self):
        self.change("_static/moseley-interactive.html")
        self.assertEqual(self.browser(self.plan()),[11,12,13])

    def test_figure_mapping(self):
        self.change("Chapter_4/F05-differential-scattering.svg")
        self.assertEqual(self.browser(self.plan()),[7])

    def test_metadata(self):
        self.change("Design/CHANGELOG.md")
        plan = self.plan()
        self.assertEqual(plan["mode"],"metadata-only")
        self.assertFalse(plan["commands"]["build"])
        self.assertEqual(self.browser(plan),[])

    def test_global_shared_change(self):
        self.change("_static/custom.css")
        self.notebook(4)
        self.full(self.plan())

    def test_unknown_addition(self):
        self.change("Chapter_4/new-file.md")
        self.full(self.plan())

    def test_deletion(self):
        p.git(self.root,"rm","--","_static/rutherford-interactive.html")
        self.full(self.plan())

    def test_rename(self):
        p.git(self.root,"mv","_static/rutherford-interactive.html","_static/new.html")
        self.full(self.plan())

    def test_mode_change(self):
        path="_static/moseley-interactive.html"
        (self.root/path).chmod(0o755)
        p.git(self.root,"add","--",path)
        self.full(self.plan())

    def test_cross_reference_change(self):
        self.notebook(4,new="../Chapter_3/experimental-quantum-physics.html")
        self.full(self.plan())

    def test_heading_change(self):
        self.notebook(4,old="# Heading",new="# Altered")
        self.full(self.plan())

    def test_manifest_identity(self):
        self.change("tools/browser_suites.json","[]")
        with self.assertRaises(ValueError):
            self.plan()

    def test_unstaged_and_untracked(self):
        path=next(iter(p.NOTEBOOKS))
        (self.root/path).write_text("unstaged")
        with self.assertRaises(ValueError):
            self.plan()
        p.git(self.root,"checkout","--",path)
        (self.root/"extra").touch()
        with self.assertRaises(ValueError):
            self.plan()

    def test_assume_unchanged(self):
        p.git(self.root,"update-index","--assume-unchanged",next(iter(p.NOTEBOOKS)))
        with self.assertRaises(ValueError):
            self.plan()

    def test_committed_exact_recomputation(self):
        self.notebook(4)
        raw=canonical(self.plan())
        self.commit()
        plan,head=p.verified_plan(self.root,self.base,raw)
        self.assertEqual(canonical(plan),raw)
        self.assertNotEqual(head,self.base)
        self.assertFalse(plan["publication_eligible"])

    def test_plan_tampering(self):
        self.notebook(4)
        plan=self.plan()
        self.commit()
        plan["commands"]["browser"]=[]
        with self.assertRaises(ValueError):
            p.verified_plan(self.root,self.base,canonical(plan))

    def test_post_plan_change(self):
        self.notebook(4)
        raw=canonical(self.plan())
        self.change("_static/custom.css")
        self.commit()
        with self.assertRaises(ValueError):
            p.verified_plan(self.root,self.base,raw)

    def test_committed_and_staged_union(self):
        self.notebook(3)
        self.commit()
        self.notebook(4)
        self.assertEqual(self.plan()["chapters"],[3,4])

    def test_wrong_base_rejected(self):
        self.notebook(4)
        with self.assertRaises((ValueError, __import__("subprocess").CalledProcessError)):
            p.staged_plan(self.root,"f"*40)

    def test_warm_cache_base_guard(self):
        self.notebook(4)
        plan=self.plan()
        marker=self.root/p.CACHE
        marker.parent.mkdir()
        (marker.parent/"html").mkdir()
        (marker.parent/"html/index.html").touch()
        (marker.parent/".doctrees").mkdir()
        (marker.parent/".doctrees/environment.pickle").touch()
        with patch.object(p,"runtime_key",return_value="runtime"):
            marker.write_bytes(canonical(p.cache_record(self.root,self.base,plan["base_tree"])))
            self.assertTrue(p.warm_cache(self.root,plan))
            marker.write_text("{}")
            self.assertFalse(p.warm_cache(self.root,plan))

    def test_incremental_build_command(self):
        self.notebook(4)
        plan=self.plan()
        self.commit()
        output=self.root.parent/"diagnostic-not-created"
        with patch.object(p,"warm_cache",return_value=True), \
             patch.object(p.isolated,"digest",return_value=p.isolated.ACCEPTED_SHA), \
             patch.object(p.isolated,"kernel_environment",return_value=({},self.root/"absent.png")), \
             patch.object(p,"require_clean"), \
             patch.object(p.subprocess,"run") as run, patch.object(p.isolated,"build") as full:
            self.assertEqual(p.build(self.root,plan,output),"incremental")
        self.assertEqual(run.call_args_list[0].args[0],["jupyter-book","build","."])
        self.assertNotIn("--all",run.call_args_list[0].args[0])
        full.assert_not_called()

    def test_cold_build_command(self):
        self.notebook(4)
        plan=self.plan()
        self.commit()
        with patch.object(p,"warm_cache",return_value=False), \
             patch.object(p.isolated,"digest",return_value=p.isolated.ACCEPTED_SHA), \
             patch.object(p,"require_clean"), \
             patch.object(p.subprocess,"run") as run, patch.object(p.isolated,"build") as full:
            self.assertEqual(p.build(self.root,plan,self.root.parent),"cold-comprehensive-build")
        self.assertEqual(run.call_args_list[0].args[0],["jupyter-book","clean",".","--all"])
        full.assert_called_once_with(self.root)

    def test_execute_verified_scoped_commands(self):
        self.notebook(4)
        plan=self.plan()
        self.commit()
        (self.root/"_build").mkdir()
        with tempfile.TemporaryDirectory() as external, \
             patch.object(p,"ROOT",self.root), \
             patch.dict(p.os.environ,{"GITHUB_ACTIONS":"false"}), \
             patch.object(p,"build",return_value="incremental"), \
             patch.object(p.focused.preflight,"run",return_value=0) as preflight, \
             patch.object(p.focused.browser,"run",return_value=0) as browser:
            report=p.execute(self.root,self.base,canonical(plan),Path(external)/"output")
        self.assertTrue(report["success"])
        self.assertEqual(browser.call_args.args[0],plan["commands"]["browser"])
        self.assertEqual(preflight.call_count,3)
        self.assertTrue((self.root/p.CACHE).is_file())

    def test_execute_failure_invalidates_cache(self):
        self.notebook(4)
        plan=self.plan()
        self.commit()
        (self.root/"_build").mkdir()
        marker=self.root/p.CACHE
        marker.write_text("{}")
        with tempfile.TemporaryDirectory() as external, \
             patch.object(p,"ROOT",self.root), \
             patch.dict(p.os.environ,{"GITHUB_ACTIONS":"false"}), \
             patch.object(p.focused.preflight,"run",return_value=1), \
             patch.object(p.focused.browser,"run") as browser:
            output=Path(external)/"output"
            with self.assertRaises(ValueError):
                p.execute(self.root,self.base,canonical(plan),output)
            self.assertFalse(json.loads((output/"prepush-report.json").read_text())["success"])
        self.assertFalse(marker.exists())
        browser.assert_not_called()

    def test_global_never_warm(self):
        self.change("_static/custom.css")
        self.assertFalse(p.warm_cache(self.root,self.plan()))


if __name__=="__main__":
    unittest.main()
