"""Exercise release dispatch boundaries without Pages credentials or remote writes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import yaml
import activation_runtime as r
import milestone_security_exception as gate


class Publication(unittest.TestCase):
    def setUp(self):
        self.sha = "b"*40
        self.env = dict(GITHUB_SHA=self.sha, MP_AUTHORIZATION="milestone:"+self.sha+":1.4.00")
        self.actor = dict(id=r.ADMIN)
        repo = dict(id=r.REPOSITORY_ID)
        self.u = dict(id=42, workflow_id=470545807, path=".github/workflows/pages.yml",
                      event="workflow_dispatch", run_attempt=1, head_branch="main", head_sha=self.sha,
                      status="completed", conclusion="success", actor=self.actor, triggering_actor=self.actor,
                      repository=repo, head_repository=repo)
        self.job = dict(name="build", conclusion="success", steps=[dict(name=r.REQUEST, conclusion="success")])
        self.art = dict(name="milestone-candidate-42-1", id=91, expired=False, digest="sha256:"+"e"*64)
        tag="d3900999bde080fb9c4541d3f6862c379e288904"
        self.rows = {
            "/git/ref/tags/v1.4.00":{"object":{"sha":r.RELEASE}},
            "/actions/runs/43/approvals":[dict(state="approved", user=self.actor, environments=[dict(name="github-pages")])],
            "/actions/runs/42/jobs?per_page=100":dict(total_count=1,jobs=[self.job]),
            "/actions/runs/42/artifacts?per_page=100":dict(total_count=1,artifacts=[self.art]),
            "/git/ref/heads/pages-snapshots":{"object":{"sha":r.SNAPSHOT}},
            "/git/ref/tags/"+r.DISPOSITION_OUTCOME:{"object":{"sha":tag}},
            "/git/tags/"+tag:dict(message="{}")}

    def call(self):
        return r.release_context(self.rows.__getitem__,self.env,"stage",dict(id=43,workflow_id=55),
                                 dict(id=42,run_attempt=1,head_sha=self.sha),self.u)

    def test_explicit_request(self):
        a,c=self.call()
        self.assertEqual(a["milestone"]["source"],r.RELEASE)
        self.assertEqual(a["preview"],r.RETAINED_PREVIEW)
        self.assertEqual(c["publisher_sha"],self.sha)
        self.assertFalse(r.ACTIVE)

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

    def test_approval_and_snapshot(self):
        self.rows["/actions/runs/43/approvals"]=[]
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/git/ref/heads/pages-snapshots"]["object"]["sha"]="0"*40
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.env["MP_AUTHORIZATION"]=""
        with self.assertRaises(ValueError): self.call()

    def test_candidate_integrity(self):
        self.art["expired"]=True
        with self.assertRaises(ValueError): self.call()
        self.art.update(expired=False,digest="invalid")
        with self.assertRaises(ValueError): self.call()
        self.setUp()
        self.rows["/git/ref/tags/v1.4.00"]["object"]["sha"]=self.sha
        with self.assertRaises(ValueError): self.call()

    def test_no_unrelated_exceptions(self):
        env=dict(GITHUB_REPOSITORY=r.REPO,GITHUB_ACTIONS="true",GITHUB_EVENT_NAME="workflow_dispatch",
                 GITHUB_REF="refs/heads/main",GITHUB_WORKFLOW_REF=r.REPO+"/.github/workflows/pages.yml@refs/heads/main")
        args = dict(mode="--tagged",env=env,event={"inputs":{"milestone_version":"1.4.00"}},
                    version="1.4.00",head=r.RELEASE,parents=[],ancestry=[])
        gate.verify_scope(**args)
        for change in (dict(head=self.sha),dict(version="1.5.00"),dict(env=dict(env,GITHUB_REF="refs/heads/development"))):
            with self.assertRaises(ValueError): gate.verify_scope(**{**args,**change})
        repo=dict(full_name=r.REPO)
        args.update(mode="--pr21", env=dict(env,GITHUB_EVENT_NAME="pull_request",GITHUB_REF="refs/pull/21/merge",GITHUB_SHA=self.sha),
                    head=self.sha,parents=[r.RELEASE,"d"*40],ancestry=[gate.PR_PARENT],
                    event=dict(number=21,pull_request=dict(head=dict(repo=repo,ref=gate.BRANCH[11:],sha="d"*40),
                                                           base=dict(repo=repo,ref="main",sha=r.RELEASE))))
        gate.verify_scope(**args)
        with self.assertRaises(ValueError): gate.verify_scope(**dict(args,ancestry=[]))
        args["event"]["number"]=22
        with self.assertRaises(ValueError): gate.verify_scope(**args)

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
        self.assertIn("475177135",job["if"])
        self.assertEqual(sum("deploy-pages@" in step.get("uses","") for step in job["steps"]),1)


def rehearse():
    def git(*args):
        return subprocess.check_output(["git",*args],text=True).strip()
    r.require(git("rev-parse","HEAD")==r.RELEASE and not r.ACTIVE,"wrong rehearsal checkout")
    r.require(git("rev-parse","refs/remotes/origin/pages-snapshots")==r.SNAPSHOT,"stale preview")
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        repo=str(work/"journal.git")
        git("init","--bare","-q",repo)
        git("--git-dir",repo,"fetch","--no-tags",str(Path.cwd()),r.SNAPSHOT+":"+r.REF)
        j=r.SnapshotJournal(repo)
        prior=json.loads(j.git("show",r.SNAPSHOT+":publication.json"))
        record=r.milestone_package(Path("_build/html"),work/"candidate",r.RELEASE,"1.4.00")
        fixture=dict(source=r.RELEASE,attempt=1,artifact_id=1,run_id=1,sha256="a"*64)
        head,anchor=r.stage_site(j,r.SNAPSHOT,None,None,work/"tx",work,(work/"candidate/html",record,fixture))
        output=json.loads((work/"tx/publication.json").read_bytes())
        r.require(prior["preview"]==output["preview"] and output["production"]==record,"assembly changed")
        r.require(r.pending_anchor(j,head)==anchor and not j.git("remote"),"unsafe rehearsal")
        report=dict(local_only=True,source=r.RELEASE,snapshot=r.SNAPSHOT,production=len(record["files"]),
                    preview=len(output["preview"]["files"]),combined=len(output["site"]),anchor=anchor)
        print("REHEARSAL",json.dumps(report))
        (Path(os.environ["RUNNER_TEMP"])/"reconciliation-diagnostics/rehearsal.json").write_bytes(r.canonical(report))


if __name__=="__main__":
    if sys.argv[1:]==["--rehearse"]:
        rehearse()
    else:
        unittest.main()
