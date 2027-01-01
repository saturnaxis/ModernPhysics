import copy
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import authoritative_reconciliation as policy
import deployment_evidence as evidence
import trusted_publisher as pub
from preview_transaction import SnapshotJournal, ZERO
from publish_preview import canonical, digest, identity, inventory


class PublisherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.production = self.root / "production"
        self.preview = self.root / "preview"
        self.production.mkdir()
        self.preview.mkdir()
        (self.production / "home.html").write_text("production")
        for n in range(324):
            (self.production / f"file-{n}").write_text(str(n))
        (self.preview / "home.html").write_text("preview")
        self.source = "a" * 40
        self.p = identity("b" * 40, "1.3.00", inventory(self.production))
        self.d = identity(self.source, "1.3.07.07.16", inventory(self.preview))
        self.pa = digest(canonical(self.p))
        for module in (pub, policy, evidence):
            p = patch.object(module, "PRODUCTION_ANCHOR", self.pa)
            p.start()
            self.addCleanup(p.stop)
        repo = self.root / "journal.git"
        subprocess.run(["git", "init", "--bare", "-q", str(repo)], check=True)
        self.j = SnapshotJournal(repo)
        self.lock = self.root / "lock"
        self.approval = dict(source=self.source, run_id=10, attempt=2, artifact_id=12, sha256="c"*64)
        repository = dict(id=pub.REPOSITORY_ID, full_name=policy.REPO)
        self.run = dict(id=10, run_attempt=2, path=".github/workflows/focused-development.yml",
                        repository=repository, head_repository=repository, head_branch=pub.BRANCH,
                        head_sha=self.source, workflow_id=pub.WORKFLOW_ID, status="completed",
                        conclusion="success", event="push")
        self.art = dict(id=12, expired=False, name="preview-candidate-10-2", digest="sha256:"+"c"*64,
                        workflow_run=dict(id=10, repository_id=pub.REPOSITORY_ID,
                        head_repository_id=pub.REPOSITORY_ID, head_branch=pub.BRANCH, head_sha=self.source))

    def stage(self, expected=ZERO):
        return pub.stage(self.j, expected, self.production, self.p, self.preview, self.d,
                         self.root/"tx", self.lock)

    def report(self):
        manifests = json.loads((pub.ROOT/"preflight_suites.json").read_text())
        plan = {k: manifests[k] for k in ("source","scientific","rendered")}
        plan.update(browser=json.loads((pub.ROOT/"browser_suites.json").read_text()),build=True)
        return dict(mode="focused", status="passed", success=True, promotion_eligible=False,
                    commit=self.source, clean=True, auto_scope="comprehensive",
                    final_provenance=dict(commit=self.source,clean=True),plan=plan,
                    stages=[dict(name=k,status="passed",exit_code=0) for k in sorted(pub.STAGES)])

    def test_exact_80_and_stage_mutations(self):
        report = self.report()
        pub.require_full(report,self.source)
        for key in ("source","scientific","rendered","browser"):
            mutant = copy.deepcopy(report)
            mutant["plan"][key].pop()
            with self.assertRaises(ValueError): pub.require_full(mutant,self.source)
        for change in (dict(exit_code=1),dict(status="failed"),dict(name="other")):
            mutant=copy.deepcopy(report)
            mutant["stages"][0].update(change)
            with self.assertRaises(ValueError): pub.require_full(mutant,self.source)

    def test_run_attempt_and_digest(self):
        pub.candidate_metadata(self.approval,self.run,self.art)
        for change in (dict(run_attempt=1),dict(conclusion="failure"),dict(head_sha="e"*40),
                       dict(path="different"),dict(id=99),dict(event="pull_request")):
            with self.assertRaises(ValueError):
                pub.candidate_metadata(self.approval,{**self.run,**change},self.art)
        for change in (dict(expired=True),dict(id=99),dict(digest="sha256:"+"e"*64),
                       dict(name="preview-candidate-10-1")):
            with self.assertRaises(ValueError):
                pub.candidate_metadata(self.approval,self.run,{**self.art,**change})

    def test_authenticated_inspection_roundtrip_and_attempt_drift(self):
        archive=self.root/"fixture.zip"
        with zipfile.ZipFile(archive,"w") as z:
            z.writestr("html/home.html",(self.preview/"home.html").read_bytes())
            z.writestr("manifest.json",canonical(self.d))
            z.writestr("validation.json",canonical(self.report()))
        approval={**self.approval,"sha256":digest(archive.read_bytes())}
        art={**self.art,"digest":"sha256:"+approval["sha256"]}
        def download(aid,token,path,sha):
            self.assertEqual(sha,approval["sha256"])
            path.write_bytes(archive.read_bytes())
        with patch.object(pub,"api_json",side_effect=[self.run,art,self.run,art]), patch.object(pub,"download",side_effect=download):
            self.assertEqual(pub.inspect_approved(approval,"fake",self.root/"inspect"),self.d)
        with patch.object(pub,"api_json",side_effect=[self.run,art,{**self.run,"run_attempt":3},art]), patch.object(pub,"download",side_effect=download):
            with self.assertRaises(ValueError): pub.inspect_approved(approval,"fake",self.root/"drift")

    def test_production_325_preserved_and_stale_blocked(self):
        head, anchor = self.stage()
        self.assertEqual(policy.pending_anchor(self.j, head),anchor)
        self.assertEqual(inventory(self.root/"tx/site"),
                         {**self.p["files"], **{"preview/"+k:v for k,v in self.d["files"].items()}})
        for expected in (ZERO,head):
            with self.assertRaises(ValueError): self.stage(expected)
        self.assertEqual(self.j.head(),head)

    def test_tampered_production_rejected(self):
        (self.production/"file-1").write_text("changed")
        with self.assertRaises(ValueError): self.stage()
        self.assertEqual(self.j.head(),ZERO)

    def test_concurrent_lock(self):
        with pub.publication_lock(self.lock):
            with self.assertRaises(BlockingIOError): self.stage()
        self.assertEqual(self.j.head(),ZERO)

    def archive(self, extra=None):
        raw=io.BytesIO()
        with tarfile.open(fileobj=raw,mode="w") as tar:
            for filename in sorted(inventory(self.root/"tx/site")):
                tar.add(self.root/"tx/site"/filename,arcname="./"+filename,recursive=False)
            if extra:
                info=tarfile.TarInfo(extra)
                info.size=1
                tar.addfile(info,io.BytesIO(b"x"))
        path=self.root/"combined.zip"
        with zipfile.ZipFile(path,"w") as z: z.writestr("artifact.tar",raw.getvalue())
        return path,digest(path.read_bytes())

    def test_archive_exact_bytes_and_unsafe_path(self):
        self.stage()
        files=inventory(self.root/"tx/site")
        archive,sha=self.archive()
        pub.verify_combined_archive(archive,sha,files)
        with self.assertRaises(ValueError): pub.verify_combined_archive(archive,"0"*64,files)
        with self.assertRaises(ValueError): pub.verify_combined_archive(archive,sha,{**files,"home.html":"0"*64})
        for bad in ("../escape","home.html","unexpected"):
            archive,sha=self.archive(bad)
            with self.assertRaises(ValueError): pub.verify_combined_archive(archive,sha,files)

    def intent(self):
        head,anchor=self.stage()
        archive,sha=self.archive()
        trusted=dict(publisher_sha="f"*40,workflow_id=22,workflow_path=".github/workflows/trusted-publisher.yml")
        intent=dict(repository=policy.REPO,snapshot_head=head,anchor=anchor,production_anchor=self.pa,
                    **trusted,run_id=23,run_attempt=1,artifact_id=24,artifact_sha256=sha,
                    artifact_name="combined-pages-23-1",mode="trusted-publication-intent",synthetic=False)
        return head, trusted, intent, archive

    def test_pre_intent_recovery_and_create_only(self):
        head,trusted,intent,_=self.intent()
        directory=self.root/"store"
        directory.mkdir()
        store=evidence.IntentStore(directory)
        ih=store.create_intent(self.j,head,intent,trusted)
        raw=pub.pre_intent_bundle(self.j,head,intent,trusted,ih,self.approval)
        fresh=self.root/"fresh"
        fresh.mkdir()
        received=pub.recover_pre_intent(self.j,head,raw,digest(raw),ih,trusted,evidence.IntentStore(fresh),self.approval)
        self.assertFalse(received["publication_authorized"])
        for invalid in ("0"*64,):
            with self.assertRaises(ValueError):
                pub.recover_pre_intent(self.j,head,raw,invalid,ih,trusted,evidence.IntentStore(fresh),self.approval)
        with self.assertRaises(ValueError):
            pub.recover_pre_intent(self.j,head,raw,digest(raw),ih,trusted,evidence.IntentStore(fresh),{**self.approval,"attempt":3})
        with self.assertRaises(FileExistsError):
            pub.recover_pre_intent(self.j,head,raw,digest(raw),ih,trusted,evidence.IntentStore(fresh),self.approval)
        with self.assertRaises(ValueError):
            pub.pre_intent_bundle(self.j,head,{**intent,"artifact_id":99},trusted,ih,self.approval)

    def test_combined_metadata(self):
        head,trusted,intent,archive=self.intent()
        repo=dict(id=pub.REPOSITORY_ID)
        run=dict(id=23,run_attempt=1,head_sha=trusted["publisher_sha"],head_branch="main",
                 repository=repo,head_repository=repo,workflow_id=22,path=trusted["workflow_path"],
                 event="workflow_dispatch",status="in_progress")
        art=dict(id=24,name=intent["artifact_name"],expired=False,digest="sha256:"+intent["artifact_sha256"],
                 workflow_run=dict(id=23,head_sha=trusted["publisher_sha"],head_branch="main",
                                   repository_id=pub.REPOSITORY_ID,head_repository_id=pub.REPOSITORY_ID))
        pub.combined_metadata(intent,trusted,run,art)
        pub.combined_metadata(intent,{**trusted,"event":"workflow_run"},{**run,"event":"workflow_run"},art)
        with self.assertRaises(ValueError): pub.combined_metadata(intent,trusted,{**run,"event":"workflow_run"},art)
        for change in (dict(head_branch=pub.BRANCH),dict(run_attempt=2),dict(status="completed")):
            with self.assertRaises(ValueError): pub.combined_metadata(intent,trusted,{**run,**change},art)
        for change in (dict(expired=True),dict(name="other"),dict(id=25)):
            with self.assertRaises(ValueError): pub.combined_metadata(intent,trusted,run,{**art,**change})
        directory=self.root/"intent-store"
        directory.mkdir()
        with patch.object(pub,"api_json",side_effect=lambda path,token: run if "/runs/" in path else art), patch.object(pub,"download",side_effect=lambda aid,token,path,sha: path.write_bytes(archive.read_bytes())):
            ih=pub.pre_submission(self.j,head,evidence.IntentStore(directory),intent,trusted,"fake",self.root/"download")
        self.assertEqual(ih,digest(canonical(intent)))

    def test_mock_retention_create_only_readback_and_restart(self):
        head,trusted,intent,_=self.intent()
        directory=self.root/"intent-store"
        directory.mkdir()
        store=evidence.IntentStore(directory)
        ih=store.create_intent(self.j,head,intent,trusted)
        objects={}
        sha="e"*40
        name="preview-intent/"+head
        def request(method,path,body=None):
            if method=="POST" and path=="/git/tags":
                objects["tag"]={**body,"sha":sha,"object":{"sha":head,"type":"commit"}}
                return {"sha":sha}
            if method=="POST":
                if "ref" in objects: raise ValueError("existing ref")
                objects["ref"]={"ref":body["ref"],"object":{"sha":sha,"type":"tag"}}
                return objects["ref"]
            return objects["tag"] if path=="/git/tags/"+sha else objects["ref"]
        client=pub.PreIntentRetention("fake")
        with patch.object(client,"_request",side_effect=request) as req:
            with self.assertRaises(ValueError): client.retain_intent(self.j,head,store,ih,trusted,self.approval)
            req.assert_not_called()
            with patch.object(pub,"ACTIVATED",True):
                tag,bh=client.retain_intent(self.j,head,store,ih,trusted,self.approval)
                with self.assertRaises(ValueError): client.retain_intent(self.j,head,store,ih,trusted,self.approval)
        fresh=pub.PreIntentRetention("fake")
        with patch.object(fresh,"_request",side_effect=request):
            raw=fresh.read_intent(head,tag,bh)
            self.assertEqual(raw,pub.pre_intent_bundle(self.j,head,intent,trusted,ih,self.approval))
            objects["ref"]["object"]["sha"]="0"*40
            with self.assertRaises(ValueError): fresh.read_intent(head,tag,bh)

    def test_read_only_workflow_contract(self):
        workflow=(pub.ROOT.parent/"Design/archive/trusted-preview-publisher-read-only.yml").read_text()
        self.assertIn("github.ref == 'refs/heads/main'",workflow)
        self.assertIn("group: modernphysics-pages-publication",workflow)
        self.assertIn("persist-credentials: false",workflow)
        self.assertIn("actions: read",workflow)
        for prohibited in ("pages: write","contents: write","id-token: write","deploy-pages","upload-pages-artifact"):
            self.assertNotIn(prohibited,workflow)

        active=(pub.ROOT.parent/".github/workflows/trusted-preview-publisher.yml").read_text()
        self.assertEqual(active.count("vars.MODERNPHYSICS_AUTHORIZATION == format"),2)
        self.assertEqual(active.count("github.run_attempt == '1'"),2)
        self.assertNotIn("push:",active)

    def test_activation_hard_disabled(self):
        self.assertFalse(pub.ACTIVATED)
        with self.assertRaises(RuntimeError): pub.deployment_gate(True)


if __name__ == "__main__":
    unittest.main()
