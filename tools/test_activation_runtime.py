"""Execute real local transport, policy, retained records and mocked GitHub API paths."""
import copy
import json
import tempfile
import subprocess
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
import activation_runtime as r
from publish_preview import canonical,digest,identity,inventory
from preview_transaction import SnapshotJournal,ZERO,REF
from preview_integration import prepare_snapshot
from deployment_evidence import IntentStore, valid_credential, RemoteRetention
from authoritative_reconciliation import pending_anchor

class CredentialTests(unittest.TestCase):
    def test_opaque_bearer_formats(self):
        for token in ("ghs_example_123", "example-token.with~opaque+value/=="):
            self.assertTrue(valid_credential(token))
            self.assertIsInstance(RemoteRetention(token), RemoteRetention)
            self.assertIsInstance(r.Custody(token), r.Custody)

    def test_reject_unsafe_credentials(self):
        for token in (None, "", "a b", "a\nB", "a\rB", "a\tB", "a:b", "a=b", "é"):
            self.assertFalse(valid_credential(token))
            with self.assertRaisesRegex(ValueError, "credential required"):
                RemoteRetention(token)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root=Path(t.name); self.prod=self.root/"production"; self.preview=self.root/"preview"
        for p,value in ((self.prod,"production"),(self.preview,"preview")):
            p.mkdir(); (p/"home.html").write_text(value)
        self.p=identity("a"*40,"1.3.00",inventory(self.prod))
        self.d=identity("b"*40,"1.3.07",inventory(self.preview))
        self.remote=self.root/"remote.git"
        subprocess.run(["git","init","--bare","-q",str(self.remote)],check=True)
        self.j=SnapshotJournal(self.remote)
        a=prepare_snapshot(self.root/"initial",self.prod,self.p,digest(canonical(self.p)),self.preview,self.d,digest(canonical(self.d)))
        pending=self.j.prepare(ZERO,self.root/"initial",a)
        self.base=self.j.reconcile(pending,self.root/"initial",a,dict(anchor=a,status="success",deployment_id=1))
    def local(self):
        transport=r.JournalTransport(self.root/"local.git",str(self.remote))
        return transport,transport.clone(self.base)
    def stage(self, milestone=None):
        t,j=self.local()
        work=self.root/"work";work.mkdir()
        h,a=r.stage_site(j,self.base,self.preview,self.d,self.root/"tx",work,milestone)
        return t,j,h,a
    def test_real_pending_and_final_transport(self):
        t,j,h,a=self.stage()
        self.assertEqual(r.production_anchor(j,h),digest(canonical(self.p)))
        self.assertEqual(t.append(self.base,h),h)
        with self.assertRaisesRegex(ValueError,"stale"): t.append(self.base,h)
        q=r.materialize(j,h,self.root/"restored")
        self.assertEqual(q["production"],self.p)
        final=j.reconcile(h,self.root/"restored",a,dict(anchor=a,status="success",deployment_id=2))
        self.assertEqual(t.append(h,final),final)
        self.assertEqual(self.j.last_committed(final)[0],final)
    def test_content_recovered_real_append_and_next_stage(self):
        t,j,h,a=self.stage()
        t.append(self.base,h)
        tx=self.root/"tx"
        manifest=json.loads((tx/"publication.json").read_bytes())
        rows=[dict(path=n,expected=d,actual=d,match=True) for n,d in manifest["site"].items()]
        from content_verified_recovery import check_fresh
        check_fresh(rows,manifest["site"])
        state=j.state(h)
        record=dict(original_conclusion="failure",native_receipt=None,fingerprints=rows,
                    fingerprints_sha256=digest(canonical(rows)))
        final=j._append(h,tx,a,{**state,"previous":h,"status":"content-recovered","recovery":record})
        t.append(h,final)
        self.assertEqual(self.j.state(final)["recovery"],record)
        self.assertEqual(self.j.state(h)["status"],"pending")
        self.assertEqual(self.j.last_committed(final)[0],final)
        nxt=self.root/"next";nxt.mkdir()
        n,_=r.stage_site(j,final,self.preview,self.d,nxt/"tx",nxt)
        self.assertEqual(r.production_anchor(j,n),digest(canonical(self.p)))
    def test_milestone_and_next_preview_baseline(self):
        m=self.root/"milestone";m.mkdir();(m/"home.html").write_text("new production")
        p=identity("c"*40,"1.4.00",inventory(m))
        approval=dict(source=p["source"],run_id=8,attempt=1,artifact_id=9,sha256="d"*64)
        t,j,h,a=self.stage((m,p,approval))
        self.assertEqual(r.production_anchor(j,h),digest(canonical(p)))
        t.append(self.base,h)
        f=j.reconcile(h,self.root/"tx",a,dict(anchor=a,status="success",deployment_id=2))
        t.append(h,f)
        nxt=self.root/"next";nxt.mkdir()
        n,_=r.stage_site(j,f,self.preview,self.d,nxt/"tx",nxt)
        self.assertEqual(r.production_anchor(j,n),digest(canonical(p)))
    def test_nonmilestone_or_wrong_source_rejected(self):
        m=self.root/"milestone";m.mkdir();(m/"home.html").write_text("new")
        p=identity("c"*40,"1.4.01.01",inventory(m))
        ap=dict(source=p["source"],run_id=8,attempt=1,artifact_id=9,sha256="d"*64)
        with self.assertRaisesRegex(ValueError,"milestone"): self.stage((m,p,ap))
        self.assertEqual(self.j.head(),self.base)
    def test_correction_must_move_production_forward(self):
        m=self.root/"correction";m.mkdir();(m/"home.html").write_text("corrected production")
        def candidate(version):
            p=identity("c"*40,version,inventory(m))
            return m,p,dict(source=p["source"],run_id=8,attempt=1,artifact_id=9,sha256="d"*64)
        t,j,h,a=self.stage(candidate("1.4.05"))
        t.append(self.base,h)
        f=j.reconcile(h,self.root/"tx",a,dict(anchor=a,status="success",deployment_id=2))
        for version in ("1.4.05","1.4.04","1.4.00"):
            work=self.root/("next-"+version);work.mkdir()
            with self.assertRaisesRegex(ValueError,"non-forward"):
                r.stage_site(j,f,self.preview,self.d,work/"tx",work,candidate(version))
        work=self.root/"next-1.5.00";work.mkdir()
        n,_=r.stage_site(j,f,self.preview,self.d,work/"tx",work,candidate("1.5.00"))
        self.assertEqual(r.production_anchor(j,n),digest(canonical(candidate("1.5.00")[1])))
    def test_live_default_blocked(self):
        with self.assertRaisesRegex(ValueError,"inactive"): r.JournalTransport(self.root/"x",r.LIVE_URL,"fake")
        with self.assertRaisesRegex(ValueError,"inactive"): r.native_post("fake",{})
        self.assertFalse(r.ACTIVE)
    def test_real_stale_head_fetch_rejected(self):
        with self.assertRaisesRegex(ValueError,"stale"): r.JournalTransport(self.root/"x",str(self.remote)).clone("f"*40)
    def test_custody_create_only_and_fresh_anchor(self):
        c=r.Custody("fake"); obj={}; name="preview-retention/native-"+self.base
        def request(method,path,body=None):
            if method=="POST" and path=="/git/tags":
                obj["tag"]={**body,"sha":"e"*40,"object":{"sha":self.base,"type":"commit"}}
                return {"sha":"e"*40}
            if method=="POST":
                if "ref" in obj: raise ValueError("already exists")
                obj["ref"]={"ref":body["ref"],"object":{"sha":body["sha"],"type":"tag"}}
                return obj["ref"]
            return obj["tag"] if path.startswith("/git/tags/") else obj["ref"]
        value={"receipt":"exact"}
        with patch.object(r,"ACTIVE",True),patch.object(c,"_request",side_effect=request):
            a=c.create_record(name,self.base,value)
            with self.assertRaises(ValueError): c.create_record(name,self.base,value)
            fresh=r.Custody("fake")
            with patch.object(fresh,"_request",side_effect=request):
                self.assertEqual(fresh.read_record(name,self.base,a),value)
                with self.assertRaisesRegex(ValueError,"digest"): fresh.read_record(name,self.base,{**a,"sha256":"0"*64})
    def context(self):
        approval={"approved":True}; path=r.EXECUTOR; sha="b"*40
        event=self.root/"event.json";event.write_text(json.dumps({"inputs":{"approval":json.dumps(approval),"approval_sha256":digest(canonical(approval))}}))
        env=dict(GITHUB_ACTIONS="true",GITHUB_REPOSITORY=r.REPO,GITHUB_REF="refs/heads/main",GITHUB_EVENT_NAME="workflow_dispatch",
                 GITHUB_RUN_ATTEMPT="1",GITHUB_SHA=sha,GITHUB_WORKFLOW_REF=r.REPO+"/"+path+"@refs/heads/main",
                 GITHUB_RUN_ID="42",GITHUB_EVENT_PATH=str(event))
        run=dict(id=42,workflow_id=4,path=path,head_sha=sha,head_branch="main",event="workflow_dispatch",run_attempt=1,status="in_progress",
                 repository={"id":r.REPOSITORY_ID},head_repository={"id":r.REPOSITORY_ID},actor={"id":r.ADMIN},triggering_actor={"id":r.ADMIN})
        rows={ "/actions/runs/42":run,"/actions/workflows/trusted-live-executor.yml":{"id":4,"path":path,"state":"active"},
               "/git/ref/heads/main":{"object":{"sha":sha}},"/actions/runs/42/approvals":[{"state":"approved","user":{"id":r.ADMIN},"environments":[{"name":"modernphysics-activation"}]}]}
        return approval,path,env,rows
    def test_authenticated_admin_and_review_rejection(self):
        approval,path,env,rows=self.context()
        read=lambda p,t:rows[p]
        self.assertEqual(r.admin_context("fake",path,"modernphysics-activation",approval,env,read)["run_id"],42)
        for k,v in (("actor",{"id":999}),("run_attempt",2),("head_sha","0"*40)):
            prior=rows["/actions/runs/42"][k];rows["/actions/runs/42"][k]=v
            with self.assertRaises(ValueError): r.admin_context("fake",path,"modernphysics-activation",approval,env,read)
            rows["/actions/runs/42"][k]=prior
        rows["/actions/runs/42/approvals"]=[]
        with self.assertRaisesRegex(ValueError,"review"): r.admin_context("fake",path,"modernphysics-activation",approval,env,read)
    def test_native_submission_exact_payload_and_no_retry(self):
        intent=dict(artifact_id=9,publisher_sha="a"*40,snapshot_head=self.base)
        post=Mock(return_value={"id":"c"*40}); ca=Mock()
        receipt=r.native_submit(intent,"b"*64,{},"fake",ca,{},post=post,token_provider=lambda _: "token",bind=lambda *args:({"id":5},"waiting"))
        post.assert_called_once_with("fake",dict(artifact_id=9,pages_build_version="a"*40,oidc_token="token"))
        self.assertEqual(receipt["deployment_id"],5); ca.create_record.assert_called_once()
        post.reset_mock();ca.reset_mock();post.side_effect=TimeoutError
        with self.assertRaises(TimeoutError): r.native_submit(intent,"b"*64,{},"fake",ca,{},post=post,token_provider=lambda _: "token",bind=lambda *args:({"id":5},"waiting"))
        post.assert_called_once();ca.create_record.assert_not_called()
    def history_fixture(self):
        run=dict(id=42,head_sha="a"*40,run_started_at="2026-01-01T00:00:00Z",updated_at="2026-01-01T00:10:00Z")
        d=dict(id=5,sha=run["head_sha"],ref="main",environment="github-pages",creator={"id":10},created_at="2026-01-01T00:01:00Z")
        s=lambda id,state,time:dict(id=id,state=state,creator={"id":10},environment="github-pages",created_at=time,log_url="https://github.com/saturnaxis/ModernPhysics/actions/runs/42/job/7")
        ss=[s(3,"success","2026-01-01T00:05:00Z"),s(2,"in_progress","2026-01-01T00:02:00Z"),s(1,"waiting","2026-01-01T00:01:00Z")]
        return run,d,ss
    def test_authentic_generic_run_binding_and_conflicts(self):
        run,d,ss=self.history_fixture()
        def hist(path,token): return [d] if path.startswith("/deployments?") else ss
        self.assertEqual(r.generic_binding(run,"fake",histories=hist,terminal=True,expected=5),(d,"success"))
        ss[0]["log_url"]="https://github.com/saturnaxis/ModernPhysics/actions/runs/99"
        with self.assertRaises(ValueError): r.generic_binding(run,"fake",histories=hist,terminal=True)
        ss[0]["log_url"]=ss[1]["log_url"];ss[1]["state"]="failure"
        with self.assertRaises(ValueError): r.generic_binding(run,"fake",histories=hist,terminal=True)
    def test_native_terminal_reconciliation(self):
        t,j,h,a=self.stage(); run,d,ss=self.history_fixture()
        trusted=dict(publisher_sha=run["head_sha"],workflow_id=4,workflow_path=r.PUBLISHER)
        run.update(status="completed",event="workflow_dispatch",actor={"id":r.ADMIN},triggering_actor={"id":r.ADMIN},
                   path=r.PUBLISHER,workflow_id=4,head_branch="main",run_attempt=1,repository={"id":r.REPOSITORY_ID},head_repository={"id":r.REPOSITORY_ID})
        intent=dict(repository=r.REPO,snapshot_head=h,anchor=a,production_anchor=r.production_anchor(j,h),**trusted,
                    run_id=42,run_attempt=1,artifact_id=9,artifact_sha256="b"*64,artifact_name="combined-pages-42-1",mode="trusted-publication-intent",synthetic=False)
        art=dict(id=9,name=intent["artifact_name"],digest="sha256:"+"b"*64,expired=False,workflow_run=dict(id=42,head_sha=run["head_sha"],head_branch="main",repository_id=r.REPOSITORY_ID,head_repository_id=r.REPOSITORY_ID))
        store_dir=self.root/"store";store_dir.mkdir();store=IntentStore(store_dir)
        ih=store.create_intent(j,h,intent,trusted)
        receipt=dict(intent_sha256=ih,deployment_id=5,pages_deployment_id="c"*40,mode="trusted-deployment-submission",synthetic=False)
        rh=store.bind_submission(j,h,ih,receipt,trusted)
        payload={"status":"succeed"}
        def get(path,token): return run if "/runs/" in path else art if "/artifacts/" in path else payload
        with patch.object(r,"get",side_effect=get),patch.object(r,"generic_binding",return_value=(d,"success")):
            self.assertEqual(r.native_observation(j,h,store,ih,rh,trusted,"fake")["status"],"success")
            payload["status"]="deployment_failed"
            with self.assertRaisesRegex(ValueError,"native outcome"): r.native_observation(j,h,store,ih,rh,trusted,"fake")
    def test_inactive_workflow_and_milestone_isolation(self):
        root=Path(__file__).resolve().parents[1]/".github/workflows"
        for f,n in (("trusted-preview-publisher.yml",2),):
            text=(root/f).read_text()
            self.assertEqual(text.count("vars.MODERNPHYSICS_AUTHORIZATION == format"),1)
            self.assertEqual(text.count("github.run_attempt == '1'"),n)
            self.assertEqual(text.count("github.ref == 'refs/heads/main'"),n)
            self.assertEqual(text.count("MP_AUTHORIZATION:"),1)
            self.assertNotIn("push:",text);self.assertIn("group: modernphysics-pages-publication",text)
        pages=(root/"pages.yml").read_text()
        self.assertIn("push:\n    branches: [development]",pages)
        for forbidden in ("deploy-pages","pages: write","id-token: write","upload-pages-artifact"):
            self.assertNotIn(forbidden,pages)
        self.assertIn("  build:",pages)
        self.assertIn("pull_request:",pages)
        pr=pages
        for forbidden in ("pull_request_target:","deploy-pages","pages: write","contents: write","id-token: write","upload-pages-artifact"):
            self.assertNotIn(forbidden,pr)
        for required in ("pull_request:","  build:","persist-credentials: false","tools/run_preflight.py source",
                         "tools/run_preflight.py scientific","tools/run_preflight.py rendered","tools/run_browser_suites.py"):
            self.assertIn(required,pr)
    def test_automatic_context_rejects_untrusted_event(self):
        from activation_runtime import automatic_context
        for step in ("stage","official-prepare","official-retain","reconcile"):
            with self.assertRaises(ValueError):
                automatic_context("unused",step,env={},reader=lambda p,t: self.fail("unexpected API call"))

    def test_automatic_positive_and_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); event=root/"event.json"
            sha="a"*40; source="b"*40; repo={"id":r.REPOSITORY_ID}
            event.write_text(json.dumps({"action":"completed","workflow_run":{"id":23,"head_sha":source}}))
            env=dict(GITHUB_ACTIONS="true",GITHUB_REPOSITORY=r.REPO,GITHUB_REF="refs/heads/main",
                     GITHUB_EVENT_NAME="workflow_run",GITHUB_RUN_ATTEMPT="1",GITHUB_SHA=sha,
                     GITHUB_WORKFLOW_REF=r.REPO+"/"+r.PUBLISHER+"@refs/heads/main",
                     GITHUB_RUN_ID="24",GITHUB_EVENT_PATH=str(event),RUNNER_TEMP=tmp)
            rows={"/actions/runs/24":dict(id=24,workflow_id=25,path=r.PUBLISHER,head_sha=sha,
                       head_branch="main",event="workflow_run",run_attempt=1,status="in_progress",
                       repository=repo,head_repository=repo),
                  "/actions/workflows/trusted-preview-publisher.yml":dict(id=25,path=r.PUBLISHER,state="active"),
                  "/git/ref/heads/main":{"object":{"sha":sha}},
                  "/actions/runs/23":dict(id=23,workflow_id=470545807,path=".github/workflows/pages.yml",
                       event="push",head_branch="development",status="completed",conclusion="success",
                       run_attempt=1,head_sha=source,repository=repo,head_repository=repo),
                  "/git/ref/heads/development":{"object":{"sha":source}},
                  "/actions/runs/23/artifacts?per_page=100":{"total_count":1,"artifacts":[
                       dict(id=26,name="preview-candidate-23-1",digest="sha256:"+"c"*64)]},
                  "/git/ref/tags/"+r.DISPOSITION_OUTCOME:{"object":{"sha":"d3900999bde080fb9c4541d3f6862c379e288904"}},
                  "/git/tags/d3900999bde080fb9c4541d3f6862c379e288904":{"message":"{}"},
                  "/git/ref/heads/pages-snapshots":{"object":{"sha":"d"*40}}}
            call=lambda step:r.automatic_context("unused",step,env,lambda p,t:rows[p],lambda:sha)
            approval,context=call("stage")
            self.assertIsNone(approval["milestone"])
            self.assertEqual(approval["preview"]["source"],source)
            self.assertEqual(context["event"],"workflow_run")
            (root/"activation").mkdir()
            (root/"activation/stage.json").write_bytes(canonical({"approval":approval}))
            self.assertEqual(call("official-prepare"),(approval,context))
            rows["/git/ref/heads/development"]["object"]["sha"]="e"*40
            with self.assertRaises(ValueError): call("stage")
            with self.assertRaises(ValueError): call("official-prepare")
            self.assertEqual(call("official-retain"),(approval,context))

    def test_exact_authorization_required(self):
        approval,path,env,rows=self.context()
        event=Path(env["GITHUB_EVENT_PATH"])
        data=json.loads(event.read_text());data["inputs"]["operation"]="disposition";event.write_text(json.dumps(data))
        read=lambda p,t:rows[p]
        check=lambda e,step="disposition",checkout=None: r.authorized_context("fake","disposition",step,approval,e,read,checkout or (lambda: e["GITHUB_SHA"]))
        with self.assertRaisesRegex(ValueError,"repository authorization"): check(env)
        good=r.authorization_value("disposition",env["GITHUB_SHA"],approval)
        env["MP_AUTHORIZATION"]=good
        self.assertEqual(check(env)["approval_sha256"],digest(canonical(approval)))
        for bad in ("",good.replace("disposition:","publish:",1),good.replace("b"*40,"c"*40,1),good[:-1]+"!"):
            with self.assertRaisesRegex(ValueError,"repository authorization"): check({**env,"MP_AUTHORIZATION":bad})
        with self.assertRaisesRegex(ValueError,"execution step"): check(env,"submit")
        with self.assertRaisesRegex(ValueError,"checkout"): check(env,checkout=lambda: "c"*40)
        rows["/actions/runs/42/approvals"]=[]
        with self.assertRaisesRegex(ValueError,"review"): check(env)
        self.assertFalse(r.ACTIVE)
    def test_native_generic_identity_recheck(self):
        intent=dict(artifact_id=9,publisher_sha="a"*40,snapshot_head=self.base)
        post=Mock();ca=Mock()
        with self.assertRaisesRegex(ValueError,"generic deployment changed"):
            r.native_submit(intent,"b"*64,{},"fake",ca,{},post=post,token_provider=lambda _: "token",
                            bind=lambda *args:({"id":5},"waiting"),expected_generic=6)
        post.assert_not_called();ca.create_record.assert_not_called()
    def test_pinned_approval_digest(self):
        value=r.authorization_value("disposition","b"*40,r.APPROVAL)
        self.assertTrue(value.startswith("disposition:"+"b"*40+":"))
        self.assertFalse(r.ACTIVE)
        print("DISPOSITION_APPROVAL_SHA256:",digest(canonical(r.APPROVAL)),flush=True)
if __name__=="__main__": unittest.main()
