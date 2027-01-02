"""Exercise release dispatch boundaries without Pages credentials or remote writes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import yaml
import activation_runtime as r


class Publication(unittest.TestCase):
    def setUp(self):
        self.sha = "b"*40
        self.env = dict(GITHUB_SHA=self.sha)
        self.preview = dict(source="c"*40,run_id=4,attempt=1,artifact_id=1,sha256="e"*64)
        self.snapshot="a"*40
        self.actor = dict(id=r.ADMIN)
        repo = dict(id=r.REPOSITORY_ID)
        self.u = dict(id=42, workflow_id=470545807, path=".github/workflows/pages.yml",
                      event="workflow_dispatch", run_attempt=1, head_branch="main", head_sha=self.sha,
                      status="completed", conclusion="success", actor=self.actor, triggering_actor=self.actor,
                      repository=repo, head_repository=repo)
        self.job = dict(name="build", conclusion="success", steps=[dict(name=r.REQUEST, conclusion="success")])
        # As GitHub reports it: the preview job is listed but skipped.
        self.other = dict(name="preview-build", conclusion="skipped", steps=[])
        self.art = dict(name="milestone-candidate-42-1", id=91, expired=False, digest="sha256:"+"e"*64)
        tag="d3900999bde080fb9c4541d3f6862c379e288904"
        self.rows = {
            "/git/ref/tags/v1.5.00":{"object":{"sha":self.sha}},
            "/git/ref/tags/v1.4.05":{"object":{"sha":self.sha}},
            "/git/ref/tags/v1.4.05.01":{"object":{"sha":self.sha}},
            "/actions/runs/43/approvals":[dict(state="approved", user=self.actor, environments=[dict(name="github-pages")])],
            "/actions/runs/42/jobs?per_page=100":dict(total_count=2,jobs=[self.job,self.other]),
            "/actions/runs/42/artifacts?per_page=100":dict(total_count=1,artifacts=[self.art]),
            "/git/ref/heads/pages-snapshots":{"object":{"sha":self.snapshot}},
            "/git/ref/tags/"+r.DISPOSITION_OUTCOME:{"object":{"sha":tag}},
            "/git/tags/"+tag:dict(message="{}")}

        pending="f"*40
        oid="1"*40
        name="preview-intent/"+pending
        intent=dict(snapshot_head=pending)
        record=dict(snapshot_head=pending,mode="pre-submission-intent",intent=intent,
                    intent_sha256=r.digest(r.canonical(intent)),candidate_approval=self.preview)
        self.rows["/git/commits/"+self.snapshot]=dict(sha=self.snapshot,parents=[dict(sha=pending)])
        self.rows["/git/ref/tags/"+name]=dict(ref="refs/tags/"+name,object=dict(type="tag",sha=oid))
        self.rows["/git/tags/"+oid]=dict(sha=oid,tag=name,object=dict(type="commit",sha=pending),
                                        message=r.canonical(record).decode())

    def call(self,version="1.5.00"):
        with patch.object(r,"release_version",return_value=version):
            return r.release_context(self.rows.__getitem__,self.env,"stage",dict(id=43,workflow_id=55),
                                 dict(id=42,run_attempt=1,head_sha=self.sha),self.u)

    def test_explicit_request(self):
        a,c=self.call()
        self.assertEqual(a["milestone"]["source"],self.sha)
        self.assertEqual(a["preview"],self.preview)
        self.assertEqual(c["publisher_sha"],self.sha)
        self.assertFalse(r.ACTIVE)

    def test_correction_versions(self):
        self.assertEqual(self.call("1.4.05")[0]["milestone"]["source"],self.sha)
        with self.assertRaises(ValueError): self.call("1.4.05.01")

    def test_no_implicit_promotion(self):
        for field, value in (("head_branch","development"),("run_attempt",2),("event","push"),
                             ("conclusion","failure"),("head_sha","a"*40),("actor",dict(id=0)),
                             ("workflow_id",475177135)):
            prior=self.u[field]
            self.u[field]=value
            with self.assertRaises(ValueError): self.call()
            self.u[field]=prior
        self.job["steps"][0]["conclusion"]="skipped"
        with self.assertRaises(ValueError): self.call()

    def test_only_a_skipped_preview_job_may_accompany_the_build(self):
        for change in (dict(conclusion="success"),dict(conclusion="failure"),dict(name="other"),
                       dict(name="build",conclusion="success")):
            self.setUp()
            self.other.update(change)
            with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/actions/runs/42/jobs?per_page=100"]["total_count"]=3
        with self.assertRaises(ValueError): self.call()

    def test_approval_and_snapshot(self):
        self.rows["/actions/runs/43/approvals"]=[]
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/git/ref/heads/pages-snapshots"]["object"]["sha"]="bad"
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/git/tags/"+"1"*40]["object"]["sha"]="2"*40
        with self.assertRaises(ValueError): self.call()

    def test_candidate_integrity(self):
        self.art["expired"]=True
        with self.assertRaises(ValueError): self.call()
        self.art.update(expired=False,digest="invalid")
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/git/ref/tags/v1.5.00"]["object"]["sha"]="c"*40
        with self.assertRaises(ValueError): self.call()

    def test_audit_has_no_unlisted_bypass(self):
        root=Path(__file__).resolve().parents[1]/".github/workflows"
        for path in root.glob("*.yml"):
            self.assertNotIn("milestone_security_exception",path.read_text().replace(
                "python -m unittest discover -s tools -p test_milestone_security_exception.py -v",""))
            self.assertNotIn("--ignore-vuln",path.read_text())
        build=(root/"pages.yml").read_text()
        self.assertEqual(build.count("python tools/release_security_audit.py "),3)
        self.assertNotIn("pip_audit",build)
        self.assertNotIn("MODERNPHYSICS_AUTHORIZATION",build)

    def test_readonly_build_and_protected_publisher(self):
        root=Path(__file__).resolve().parents[1]/".github/workflows"
        build=yaml.safe_load((root/"pages.yml").read_text())
        self.assertIs(build[True]["workflow_dispatch"]["inputs"]["publish"]["default"],False)
        self.assertEqual(build["permissions"],{"contents":"read"})
        self.assertEqual(build["jobs"]["build"]["steps"][-1]["name"],r.REQUEST)
        pub=yaml.safe_load((root/"trusted-preview-publisher.yml").read_text())
        job=pub["jobs"]["publish"]
        self.assertEqual(job["environment"],"github-pages")
        self.assertIn("470545807",job["if"])
        self.assertNotIn("475177135",job["if"])
        self.assertIn("github.event.workflow_run.event == 'push'",job["if"])
        self.assertIn("github.event.workflow_run.event == 'workflow_dispatch'",job["if"])
        self.assertEqual({p.name for p in root.glob("*.yml")},{"pages.yml","trusted-preview-publisher.yml"})
        self.assertEqual(build[True]["push"],{"branches":["development"]})
        self.assertEqual(build["jobs"]["build"]["if"],"github.event_name == 'pull_request' || (github.event_name == 'workflow_dispatch' && !inputs.regression_acceptance)")
        preview=build["jobs"]["preview-build"]
        self.assertEqual(preview["permissions"],{"contents":"read","actions":"read"})
        self.assertNotIn("environment",preview)
        self.assertIn("github.event_name == 'push'",preview["if"])
        self.assertIn("github.ref == 'refs/heads/development'",preview["if"])
        self.assertNotIn("continue-on-error",preview)
        self.assertTrue(all("continue-on-error" not in step for step in preview["steps"]))
        self.assertEqual(sum("deploy-pages@" in step.get("uses","") for step in job["steps"]),1)


def rehearse():
    def git(*args):
        return subprocess.check_output(["git",*args],text=True).strip()
    source=git("rev-parse","HEAD")
    snapshot=git("rev-parse","refs/remotes/origin/pages-snapshots")
    r.require(not r.ACTIVE,"unsafe rehearsal")
    legacy=("environment.yml","render-environment.yml","package-list.txt")
    tracked=git("ls-files","-z").strip(chr(0)).split(chr(0))
    for name in tracked:
        if name.startswith("Design/") or name== "tools/test_milestone_publication.py":
            continue
        r.require(name not in legacy,"obsolete export retained")
        if Path(name).suffix in (".py",".yml",".yaml",".ipynb",".js",".json",".sh",".md",".txt",".rst",".toml",".html"):
            data=Path(name).read_bytes()
            r.require(not any(old.encode() in data for old in legacy),"legacy dependency in "+name)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        repo=str(work/"journal.git")
        git("init","--bare","-q",repo)
        git("--git-dir",repo,"fetch","--no-tags",str(Path.cwd()),snapshot+":"+r.REF)
        j=r.SnapshotJournal(repo)
        prior=json.loads(j.git("show",snapshot+":publication.json"))
        version=prior["production"]["version"].split(".")
        future="1."+str(int(version[1])+1)+".00"
        record=r.milestone_package(Path("_build/html"),work/"candidate",source,future)
        fixture=dict(source=source,attempt=1,artifact_id=1,run_id=1,sha256="a"*64)
        head,anchor=r.stage_site(j,snapshot,None,None,work/"tx",work,(work/"candidate/html",record,fixture),retained=prior["preview"])
        output=json.loads((work/"tx/publication.json").read_bytes())
        r.require(prior["preview"]==output["preview"] and output["production"]==record,"assembly changed")
        r.require(r.pending_anchor(j,head)==anchor and not j.git("remote"),"unsafe rehearsal")
        report=dict(local_only=True,synthetic_version=future,source=source,snapshot=snapshot,production=len(record["files"]),
                    preview=len(output["preview"]["files"]),combined=len(output["site"]),anchor=anchor)
        print("REHEARSAL",json.dumps(report))
        (Path(os.environ["RUNNER_TEMP"])/"reconciliation-diagnostics/rehearsal.json").write_bytes(r.canonical(report))


if __name__=="__main__":
    if sys.argv[1:]==["--rehearse"]:
        rehearse()
    else:
        unittest.main()
