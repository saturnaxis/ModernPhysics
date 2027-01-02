"""Protected Pages publisher. Live operations require authenticated GitHub context."""
import base64
import http.client
import json
import os
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from bootstrap_abandonment import get
from bootstrap_evidence import collect, history
from bootstrap_lifecycle import stamp
from bootstrap_operational import isolation, verify_inventory, ACCEPTED_TAGS, ACCEPTED_REHEARSAL_HEADS, classify
from bootstrap_resolution import LIVE_URL, REF, TAG, BOOTSTRAP, readback
from protected_remote_rehearsal import rules
from deployment_evidence import (require, valid_credential, hexid, positive, RemoteRetention, IntentStore,
                                 recover_retained, validate_receipt, REPOSITORY_ID)
from trusted_publisher import (PreIntentRetention, pre_submission, combined_metadata,
                               publication_lock)
from trusted_preview import NoRedirect
from authoritative_reconciliation import (pending_anchor, production_anchor, prior_production, assess)
from preview_transaction import SnapshotJournal
from preview_integration import prepare_snapshot, recover
from publish_preview import canonical, digest, inventory, verify
from release_policy import publishable
from live_executor import APPROVAL, CHILD, TAG_OBJECT, RETENTION, EVIDENCE, recover_exact
from live_disposition_preparation import atomic_command
from publisher_installation import inspect, BRANCH

ACTIVE = False
REPO = "saturnaxis/ModernPhysics"
ADMIN = 4674360
PUBLISHER = ".github/workflows/trusted-preview-publisher.yml"
EXECUTOR = ".github/workflows/trusted-live-executor.yml"
DISPOSITION_INTENT = "preview-intent/disposition-" + BOOTSTRAP
DISPOSITION_OUTCOME = "preview-retention/disposition-" + BOOTSTRAP

def admin_context(token, path, environment, approval, env=None, reader=get):
    """Verify authenticated dispatch, current trusted checkout, and actual environment review."""
    env = os.environ if env is None else env
    sha=env.get("GITHUB_SHA")
    require(env.get("GITHUB_ACTIONS")=="true" and env.get("GITHUB_REPOSITORY")==REPO
            and env.get("GITHUB_REF")=="refs/heads/main" and env.get("GITHUB_EVENT_NAME")=="workflow_dispatch"
            and env.get("GITHUB_RUN_ATTEMPT")=="1" and hexid(sha,40)
            and env.get("GITHUB_WORKFLOW_REF")==REPO+"/"+path+"@refs/heads/main",
            "restricted trusted main dispatch required")
    run_id=int(env["GITHUB_RUN_ID"])
    event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    raw=canonical(approval)
    require(event.get("inputs",{}).get("approval_sha256")==digest(raw)
            and json.loads(event["inputs"]["approval"])==approval,"exact administrator approval digest mismatch")
    def read(p): return reader(p,token)
    run=read(f"/actions/runs/{run_id}")
    wf=read("/actions/workflows/"+path.rsplit("/",1)[1])
    require(run.get("id")==run_id and run.get("workflow_id")==wf.get("id") and wf.get("path")==path
            and wf.get("state")=="active" and run.get("path")==path and run.get("head_sha")==sha
            and run.get("head_branch")=="main" and run.get("event")=="workflow_dispatch"
            and run.get("run_attempt")==1 and run.get("status")=="in_progress"
            and run.get("repository",{}).get("id")==REPOSITORY_ID
            and run.get("head_repository",{}).get("id")==REPOSITORY_ID
            and run.get("actor",{}).get("id")==ADMIN and run.get("triggering_actor",{}).get("id")==ADMIN
            and read("/git/ref/heads/main")["object"]["sha"]==sha,"untrusted administrative run")
    reviews=read(f"/actions/runs/{run_id}/approvals")
    relevant=[r for r in reviews if any(e.get("name")==environment for e in r.get("environments",[]))]
    require(len(relevant)==1 and relevant[0].get("state")=="approved"
            and relevant[0].get("user",{}).get("id")==ADMIN,"protected administrator review missing or ambiguous")
    return dict(publisher_sha=sha, workflow_id=run["workflow_id"], workflow_path=path,
                run_id=run_id, run_attempt=1, reviewer_id=ADMIN)

def authorization_value(operation, sha, approval):
    """Bind the administrator's independent authorization to one operation and installed main."""
    require(operation in ("disposition","recover-disposition","publish","reconcile") and hexid(sha,40),
            "invalid authorization scope")
    return operation+":"+sha+":"+digest(canonical(approval))

def authorized_context(token, operation, step, approval, env=None, reader=get, checkout=None):
    env=os.environ if env is None else env
    require(step in (("stage","official-prepare","official-retain") if operation=="publish" else (operation,)),
            "invalid execution step")
    require(env.get("MP_AUTHORIZATION")==authorization_value(operation,env.get("GITHUB_SHA"),approval),
            "exact repository authorization missing or changed")
    event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    require(event.get("inputs",{}).get("operation")==operation,"dispatch operation changed")
    path=EXECUTOR if operation in ("disposition","recover-disposition") else PUBLISHER
    environment="github-pages" if operation=="publish" else "modernphysics-activation"
    context=admin_context(token,path,environment,approval,env,reader)
    if checkout is None:
        checkout=lambda:subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    require(checkout()==context["publisher_sha"],"checkout mismatch")
    return dict(context,operation=operation,approval_sha256=digest(canonical(approval)))

REQUEST = "Confirm approved chapter publication request"

def release_version():
    return (Path(__file__).resolve().parents[1]/"VERSION").read_text().strip()

def retained_candidate(read, snapshot):
    """Recover the accepted preview identity from protected pre-submission evidence."""
    require(hexid(snapshot,40),"invalid snapshot")
    terminal=read("/git/commits/"+snapshot)
    require(terminal["sha"]==snapshot and len(terminal["parents"])==1,"ambiguous terminal snapshot")
    pending=terminal["parents"][0]["sha"]
    require(hexid(pending,40),"missing pending transaction")
    name="preview-intent/"+pending
    ref=read("/git/ref/tags/"+name)
    oid=ref["object"]["sha"]
    require(ref["ref"]=="refs/tags/"+name and ref["object"]["type"]=="tag" and hexid(oid,40),"invalid intent ref")
    tag=read("/git/tags/"+oid)
    require(tag["sha"]==oid and tag["tag"]==name and tag["object"]["sha"]==pending
            and tag["object"]["type"]=="commit","unbound intent")
    raw=tag["message"].encode()
    record=json.loads(raw)
    require(canonical(record)==raw and record["snapshot_head"]==pending
            and record["mode"]=="pre-submission-intent" and record["intent"]["snapshot_head"]==pending
            and digest(canonical(record["intent"]))==record["intent_sha256"],"invalid preview evidence")
    candidate=record["candidate_approval"]
    require(set(candidate)=={"source","run_id","attempt","artifact_id","sha256"} and hexid(candidate["source"],40)
            and hexid(candidate["sha256"],64) and all(positive(candidate[k]) for k in ("run_id","attempt","artifact_id")),
            "invalid retained preview")
    return candidate

def release_context(read, env, step, run, upstream, u):
    """Bind an explicit admin build to the reviewed main publisher and retained preview."""
    sha = env["GITHUB_SHA"]
    uid = upstream["id"]
    require(step in ("stage","official-prepare","official-retain")
            and u.get("id") == uid and u.get("workflow_id") == 470545807
            and u.get("path") == ".github/workflows/pages.yml" and u.get("event") == "workflow_dispatch"
            and u.get("run_attempt") == upstream.get("run_attempt") == 1
            and u.get("head_branch") == "main" and u.get("head_sha") == upstream.get("head_sha") == sha
            and u.get("status") == "completed" and u.get("conclusion") == "success"
            and u.get("actor",{}).get("id") == u.get("triggering_actor",{}).get("id") == ADMIN
            and u.get("repository",{}).get("id") == u.get("head_repository",{}).get("id") == REPOSITORY_ID,
            "untrusted milestone dispatch")
    version = release_version()
    require(publishable(version)
            and read("/git/ref/tags/v"+version)["object"]["sha"]==sha,"release tag mismatch")
    reviews = [v for v in read(f"/actions/runs/{run['id']}/approvals")
               if any(e.get("name") == "github-pages" for e in v["environments"])]
    require(len(reviews)==1 and reviews[0]["state"]=="approved" and reviews[0]["user"]["id"]==ADMIN,
            "protected administrator review required")
    jobs = read(f"/actions/runs/{uid}/jobs?per_page=100")
    # GitHub also lists the preview job, which is skipped for a release build.
    build = [j for j in jobs["jobs"] if j["name"]=="build"]
    others = [j for j in jobs["jobs"] if j["name"]!="build"]
    require(jobs["total_count"] == len(jobs["jobs"]) and len(build)==1 and build[0]["conclusion"]=="success"
            and all(j["name"]=="preview-build" and j["conclusion"]=="skipped" for j in others)
            and sum(s["name"]==REQUEST and s["conclusion"]=="success" for s in build[0]["steps"])==1,
            "no explicit publication request")
    arts = read(f"/actions/runs/{uid}/artifacts?per_page=100")
    matches = [a for a in arts["artifacts"] if a["name"]==f"milestone-candidate-{uid}-1"]
    require(arts["total_count"]==len(arts["artifacts"]) and len(matches)==1
            and matches[0]["expired"] is False and positive(matches[0]["id"])
            and re.fullmatch("sha256:[0-9a-f]{64}",matches[0].get("digest","")), "invalid milestone artifact")
    if step=="stage":
        snapshot=read("/git/ref/heads/pages-snapshots")["object"]["sha"]
    else:
        snapshot=json.loads((Path(env["RUNNER_TEMP"])/"activation/stage.json").read_bytes())["approval"]["expected_head"]
    preview=retained_candidate(read,snapshot)
    tag="d3900999bde080fb9c4541d3f6862c379e288904"
    require(read("/git/ref/tags/"+DISPOSITION_OUTCOME)["object"]["sha"]==tag,"changed disposition")
    outcome=dict(tag=tag,sha256=digest(read("/git/tags/"+tag)["message"].encode()))
    milestone=dict(source=sha,run_id=uid,attempt=1,artifact_id=matches[0]["id"],sha256=matches[0]["digest"][7:])
    approval=dict(expected_head=snapshot,preview=preview,milestone=milestone,disposition_outcome=outcome)
    return approval,dict(publisher_sha=sha,workflow_id=run["workflow_id"],workflow_path=PUBLISHER,
                run_id=run["id"],run_attempt=1,event="workflow_run",operation="publish",approval_sha256=digest(canonical(approval)))

def retained_release(approval, context):
    return context.get("event")=="workflow_run" and bool(approval.get("milestone"))

def check_source(approval, context, token):
    if retained_release(approval, context):
        version=release_version()
        require(approval["milestone"]["source"]==context["publisher_sha"]
                and get("/git/ref/heads/main",token)["object"]["sha"]==context["publisher_sha"]
                and get("/git/ref/tags/v"+version,token)["object"]["sha"]==context["publisher_sha"],"stale production source")
    else:
        require(get("/git/ref/heads/"+BRANCH,token)["object"]["sha"]==approval["preview"]["source"],"development changed before submission")
        if approval["milestone"]:
            require(get("/git/ref/heads/main",token)["object"]["sha"]==approval["milestone"]["source"],"milestone source changed")

def automatic_context(token, step, env=None, reader=get, checkout=None):
    """Separate explicit milestone builds from routine automatic previews."""
    env=os.environ if env is None else env
    sha=env.get("GITHUB_SHA")
    require(step in ("stage","official-prepare","official-retain") and
            env.get("GITHUB_ACTIONS")=="true" and env.get("GITHUB_REPOSITORY")==REPO
            and env.get("GITHUB_REF")=="refs/heads/main" and env.get("GITHUB_EVENT_NAME")=="workflow_run"
            and env.get("GITHUB_RUN_ATTEMPT")=="1" and hexid(sha,40)
            and env.get("GITHUB_WORKFLOW_REF")==REPO+"/"+PUBLISHER+"@refs/heads/main",
            "restricted automatic publisher required")
    read=lambda p:reader(p,token)
    run_id=int(env["GITHUB_RUN_ID"])
    run=read(f"/actions/runs/{run_id}")
    wf=read("/actions/workflows/trusted-preview-publisher.yml")
    require(run.get("id")==run_id and run.get("workflow_id")==wf.get("id")
            and wf.get("path")==PUBLISHER and wf.get("state")=="active"
            and run.get("path")==PUBLISHER and run.get("head_sha")==sha
            and run.get("head_branch")=="main" and run.get("event")=="workflow_run"
            and run.get("run_attempt")==1 and run.get("status")=="in_progress"
            and run.get("repository",{}).get("id")==REPOSITORY_ID
            and run.get("head_repository",{}).get("id")==REPOSITORY_ID
            and read("/git/ref/heads/main")["object"]["sha"]==sha,"untrusted automatic run")
    if checkout is None:
        checkout=lambda:subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    require(checkout()==sha,"checkout mismatch")
    event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    upstream=event["workflow_run"]
    uid=upstream["id"]
    u=read(f"/actions/runs/{uid}")
    if u.get("workflow_id")==470545807 and u.get("event")=="workflow_dispatch":
        require(event.get("action")=="completed","incomplete milestone event")
        return release_context(read, env, step, run, upstream, u)
    require(event.get("action")=="completed" and u.get("id")==uid
            and u.get("workflow_id")==470545807 and u.get("path")==".github/workflows/pages.yml"
            and u.get("event")=="push" and u.get("head_branch")=="development"
            and u.get("status")=="completed" and u.get("conclusion")=="success"
            and u.get("run_attempt")==1 and upstream.get("head_sha")==u.get("head_sha")
            and u.get("repository",{}).get("id")==REPOSITORY_ID
            and u.get("head_repository",{}).get("id")==REPOSITORY_ID
            and (step=="official-retain" or read("/git/ref/heads/development")["object"]["sha"]==u["head_sha"]),
            "untrusted or stale upstream candidate")
    arts=read(f"/actions/runs/{uid}/artifacts?per_page=100")
    require(arts["total_count"]==len(arts["artifacts"]),"incomplete artifact inventory")
    candidates=[a for a in arts["artifacts"] if a["name"]==f"preview-candidate-{uid}-1"]
    require(len(candidates)==1,"missing or ambiguous candidate")
    a=candidates[0]
    require(re.fullmatch(r"sha256:[0-9a-f]{64}",a.get("digest","")) is not None,"candidate digest missing")
    preview=dict(source=u["head_sha"],run_id=uid,attempt=1,artifact_id=a["id"],sha256=a["digest"][7:])
    tag="d3900999bde080fb9c4541d3f6862c379e288904"
    require(read("/git/ref/tags/"+DISPOSITION_OUTCOME)["object"]["sha"]==tag,"disposition tag changed")
    raw=read("/git/tags/"+tag)["message"].encode()
    outcome=dict(tag=tag,sha256=digest(raw))
    root=Path(env["RUNNER_TEMP"])/"activation"
    if step=="stage":
        approval=dict(expected_head=read("/git/ref/heads/pages-snapshots")["object"]["sha"],
                      preview=preview,milestone=None,disposition_outcome=outcome)
    else:
        approval=json.loads((root/"stage.json").read_bytes())["approval"]
        require(approval["preview"]==preview and approval["milestone"] is None
                and approval["disposition_outcome"]==outcome,"automatic approval changed")
    return approval,dict(publisher_sha=sha,workflow_id=run["workflow_id"],workflow_path=PUBLISHER,
                run_id=run_id,run_attempt=1,event="workflow_run",operation="publish",approval_sha256=digest(canonical(approval)))

class JournalTransport:
    """One append-only expected-head push; fresh readback; no retry."""
    def __init__(self, repo, remote, token=None):
        self.repo=Path(repo)
        self.remote=str(remote)
        self.env=dict(os.environ)
        for k in list(self.env):
            if k.startswith("GIT_CONFIG_"):
                self.env.pop(k)
        self.env["GIT_TERMINAL_PROMPT"]="0"
        if self.remote==LIVE_URL:
            require(ACTIVE and valid_credential(token),"live transport inactive")
            self.env.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
            self.protocol="https"
        else:
            require(token is None and Path(self.remote).is_absolute() and Path(self.remote).is_dir(),"disposable local remote required")
            self.protocol="file"
    def git(self,*args):
        return subprocess.check_output(["git","--git-dir",str(self.repo),"-c","protocol.allow=never",
            "-c","protocol."+self.protocol+".allow=always",*args],env=self.env,timeout=120).decode().strip()
    def head(self):
        rows=self.git("ls-remote","--refs",self.remote,REF).splitlines()
        require(len(rows)==1,"missing or ambiguous remote journal")
        sha,ref=rows[0].split("\t")
        require(ref==REF and hexid(sha,40),"invalid journal ref")
        return sha
    def clone(self,expected):
        require(not self.repo.exists(),"local checkout exists")
        subprocess.run(["git","init","--bare",str(self.repo)],check=True,stdout=subprocess.DEVNULL)
        require(self.head()==expected,"stale remote journal")
        self.git("fetch","--no-tags",self.remote,REF+":"+REF)
        j=SnapshotJournal(self.repo)
        require(j.head()==expected and self.head()==expected,"journal changed during fetch")
        return j
    def append(self,previous,head):
        require(hexid(previous,40) and hexid(head,40) and self.head()==previous,"stale remote journal")
        require(self.git("rev-list","--parents","-n","1",head)==head+" "+previous,"non-append journal update")
        try:
            self.git("push","--atomic","--force-with-lease="+REF+":"+previous,self.remote,head+":"+REF)
        except (OSError,subprocess.SubprocessError):
            # Even if the server applied the update, only exact fresh readback qualifies.
            pass
        require(self.head()==head,"unresolved journal push; no retry")
        # Fetch exact remote bytes independently, compare commit/tree and recheck head.
        fresh=self.repo.parent/("readback-"+head+".git")
        other=JournalTransport(fresh,self.remote,None) if self.protocol=="file" else None
        if other is None:
            subprocess.run(["git","init","--bare",str(fresh)],check=True,stdout=subprocess.DEVNULL)
            other=object.__new__(JournalTransport)
            other.repo,other.remote,other.env,other.protocol=fresh,self.remote,self.env,self.protocol
            other.git("fetch","--no-tags",self.remote,REF+":"+REF)
            remote_j=SnapshotJournal(fresh)
        else:
            remote_j=other.clone(head)
        require(remote_j.head()==head and self.head()==head,"journal fresh readback mismatch")
        return head

class Custody(RemoteRetention):
    """Create-only protected annotated tags; independent identities required on recovery."""
    def create_record(self,name,commit,value):
        require(ACTIVE and hexid(commit,40),"custody write inactive")
        require(re.fullmatch(r"preview-(?:intent|retention)/(?:disposition|native|outcome)-[0-9a-f]{40}",name),"invalid custody name")
        raw=canonical(value)
        require(len(raw)<=2*1024*1024,"custody size")
        tag=self._request("POST","/git/tags",{"tag":name,"message":raw.decode(),"object":commit,
             "type":"commit","tagger":{"name":"ModernPhysics custody","email":"retention@invalid"}})
        sha=tag.get("sha")
        require(hexid(sha,40),"bad custody tag")
        ref=self._request("POST","/git/refs",{"ref":"refs/tags/"+name,"sha":sha})
        self.check_ref(ref,name,sha)
        anchor=dict(tag=sha,sha256=digest(raw))
        require(self.read_record(name,commit,anchor)==value,"custody fresh readback mismatch")
        print("CUSTODY_ANCHOR",name,canonical(anchor).decode(),flush=True)
        return anchor
    @staticmethod
    def check_ref(ref,name,sha):
        require(ref.get("ref")=="refs/tags/"+name and ref.get("object",{}).get("sha")==sha and ref.get("object",{}).get("type")=="tag","custody ref mismatch")
    def read_record(self,name,commit,anchor):
        require(set(anchor)=={"tag","sha256"} and hexid(anchor["tag"],40) and hexid(anchor["sha256"],64),"independent custody identity required")
        path="/git/ref/tags/"+name
        self.check_ref(self._request("GET",path),name,anchor["tag"])
        tag=self._request("GET","/git/tags/"+anchor["tag"])
        require(tag.get("sha")==anchor["tag"] and tag.get("tag")==name and tag.get("object",{}).get("sha")==commit
                and tag.get("object",{}).get("type")=="commit","custody tag target mismatch")
        raw=tag["message"].encode()
        require(len(raw)<=2*1024*1024 and digest(raw)==anchor["sha256"],"custody digest mismatch")
        value=json.loads(raw)
        require(canonical(value)==raw,"noncanonical custody")
        self.check_ref(self._request("GET",path),name,anchor["tag"])
        return value

def disposition(root,token,approval,context,custody):
    require(ACTIVE and approval==APPROVAL,"disposition inactive or approval changed")
    isolation(token); rules(token)
    repo=recover_exact(root/"pinned",token)
    collect(root/"refresh",token)
    require(digest((root/"refresh/evidence.json").read_bytes())==EVIDENCE,"current accepted evidence changed")
    isolation(token)
    transport=JournalTransport(repo,LIVE_URL,token)
    record=dict(approval=approval,context=context,operation="single-atomic-disposition")
    anchor=custody.create_record(DISPOSITION_INTENT,BOOTSTRAP,record)
    require(custody.read_record(DISPOSITION_INTENT,BOOTSTRAP,anchor)==record,"intent not retained")
    verify_inventory(get("/git/matching-refs/tags/preview-",token),
                     {**ACCEPTED_TAGS,"refs/tags/"+DISPOSITION_INTENT:anchor["tag"]})
    require(transport.head()==BOOTSTRAP,"disposition head changed")
    rules(token)
    try:
        p=subprocess.run(["git","--git-dir",str(repo),*atomic_command(CHILD,TAG_OBJECT)[1:]],
                         env=transport.env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
        code=p.returncode
    except (OSError,subprocess.SubprocessError):
        code=None
    result=classify(repo,LIVE_URL,CHILD,TAG_OBJECT,RETENTION)
    value=dict(intent=anchor,context=context,result=result,exit_code=code)
    out=custody.create_record(DISPOSITION_OUTCOME,BOOTSTRAP,value)
    require(result["outcome"]=="prepared-transaction-verified","disposition unresolved; never retry")
    return out

def recover_disposition(root,token,approval,context,custody):
    require(ACTIVE and set(approval) in ({"intent"},{"intent","outcome"}),"independent intent required")
    original=custody.read_record(DISPOSITION_INTENT,BOOTSTRAP,approval["intent"])
    require(original.get("approval")==APPROVAL and original.get("operation")=="single-atomic-disposition","disposition intent mismatch")
    repo=recover_exact(root/"pinned",token)
    result=classify(repo,LIVE_URL,CHILD,TAG_OBJECT,RETENTION)
    if approval.get("outcome"):
        out=approval["outcome"]
        old=custody.read_record(DISPOSITION_OUTCOME,BOOTSTRAP,out)
        require(old["intent"]==approval["intent"] and old["result"]["outcome"]==result["outcome"],"retained disposition outcome mismatch")
    else:
        out=custody.create_record(DISPOSITION_OUTCOME,BOOTSTRAP,dict(intent=approval["intent"],context=context,result=result,exit_code=None))
    require(result["outcome"]=="prepared-transaction-verified","unresolved; no retry")
    return out

def materialize(journal,head,tx):
    """Restore exact journal bytes, not a new build."""
    tx.mkdir()
    raw=subprocess.check_output(["git","--git-dir",str(journal.repo),"show",head+":publication.json"])
    rec=json.loads(raw)
    require(canonical(rec)==raw,"noncanonical journal manifest")
    (tx/"publication.json").write_bytes(raw)
    site=tx/"site"; site.mkdir()
    names=journal.git("ls-tree","-r","--name-only",head).splitlines()
    require(set(names)=={"state.json","publication.json",*("site/"+n for n in rec["site"])},"unexpected journal tree")
    for name,sha in rec["site"].items():
        p=site/name
        require(p.resolve().is_relative_to(site.resolve()) and not p.exists(),"unsafe journal path")
        data=subprocess.check_output(["git","--git-dir",str(journal.repo),"show",head+":site/"+name])
        require(digest(data)==sha,"journal byte mismatch")
        p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
    require(inventory(site)==rec["site"],"journal inventory mismatch")
    return rec

def stage_site(journal,previous,preview,preview_record,tx,work,milestone=None,*,retained=None):
    require(journal.head()==previous,"unexpected journal head")
    state=journal.state(previous)
    require(state and state["status"] in ("abandoned","committed","failed","content-recovered"),"unresolved pending snapshot")
    if previous==CHILD:
        require(state["status"]=="abandoned","disposition missing")
    prior=prior_production(journal,previous)
    last=journal.last_committed(previous)
    baseline=last[0] if last else BOOTSTRAP
    rec=materialize(journal,baseline,work/"baseline")
    require(rec["production"]==prior,"retained baseline mismatch")
    if preview is None:
        require(milestone and previous==baseline and retained and rec["preview"]["source"]==retained["source"]
                and state["anchor"]==digest(canonical(rec)) and rec["preview"]["files"],"invalid retained preview")
        preview,preview_record=work/"baseline/site/preview",rec["preview"]
    prod=work/"production"; prod.mkdir()
    for n in prior["files"]:
        p=prod/n; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((work/"baseline/site"/n).read_bytes())
    verify(prod,prior,digest(canonical(prior)))
    new=prior
    if milestone:
        prod,new,approved=milestone
        verify(prod,new,digest(canonical(new)))
    else:
        approved=None
    policy=dict(mode="milestone" if milestone else "preview",previous_production_anchor=digest(canonical(prior)),
                production_anchor=digest(canonical(new)),milestone=approved)
    anchor=prepare_snapshot(tx,prod,new,policy["production_anchor"],preview,preview_record,digest(canonical(preview_record)))
    head=journal.prepare(previous,tx,anchor,policy=policy)
    require(pending_anchor(journal,head)==anchor,"pending policy mismatch")
    return head,anchor

def run_url(value,run_id):
    if not isinstance(value,str): return False
    u=urlsplit(value)
    return u.scheme=="https" and u.netloc=="github.com" and not u.query and not u.fragment and bool(
        re.fullmatch(r"/saturnaxis/ModernPhysics/actions/runs/"+str(run_id)+r"(?:/job/[0-9]+)?/?",u.path))

def generic_binding(run, token, *, read=get, histories=history, terminal=False, expected=None):
    """Use actual Actions environment deployment, never manufacture a generic payload."""
    deps=histories("/deployments?environment=github-pages&per_page=100",token)
    require(all(a["id"]>b["id"] for a,b in zip(deps,deps[1:])),"unordered deployment history")
    found=[]
    from datetime import datetime,timezone
    start=stamp(run["run_started_at"]); end=stamp(run["updated_at"]) if terminal else datetime.now(timezone.utc)
    for d in deps:
        if d.get("sha")!=run["head_sha"] or d.get("ref") not in ("main","refs/heads/main") or d.get("environment")!="github-pages": continue
        created=stamp(d["created_at"])
        if not start<=created<=end: continue
        ss=histories(f'/deployments/{d["id"]}/statuses?per_page=100',token)
        if any(run_url(s.get("log_url") or s.get("target_url"),run["id"]) for s in ss):
            found.append((d,ss))
    require(len(found)==1 and deps[0]["id"]==found[0][0]["id"],"ambiguous or superseded Actions deployment")
    d,ss=found[0]
    require(expected is None or d["id"]==expected,"generic identity changed")
    creator=d.get("creator",{}).get("id")
    require(positive(creator) and bool(ss) and all(s.get("environment")=="github-pages" and s.get("creator",{}).get("id")==creator for s in ss),"untrusted deployment status creator")
    times=[stamp(s["created_at"]) for s in ss]
    require(all(a["id"]>b["id"] for a,b in zip(ss,ss[1:])) and all(a>=b for a,b in zip(times,times[1:]))
            and all(start<=t<=end for t in times),"invalid deployment history chronology")
    states=[s.get("state") for s in ss]
    require(all(s in ("waiting","queued","pending","in_progress","success","failure","error") for s in states),"unknown deployment history")
    endings=[s for s in states if s in ("success","failure","error")]
    if terminal:
        require(len(endings)==1 and endings[0]==states[0] and run_url(ss[0].get("log_url") or ss[0].get("target_url"),run["id"]),"unresolved or conflicting outcome")
    else:
        require(not endings,"deployment not fresh")
    require(histories("/deployments?environment=github-pages&per_page=100",token)==deps
            and histories(f'/deployments/{d["id"]}/statuses?per_page=100',token)==ss,"deployment history changed")
    return d,states[0]

def oidc(env):
    u=urlsplit(env["ACTIONS_ID_TOKEN_REQUEST_URL"])
    require(u.scheme=="https" and u.hostname and u.hostname.endswith(".actions.githubusercontent.com")
            and not u.username and not u.password and u.port in (None,443) and not u.fragment,"unexpected OIDC endpoint")
    req=Request(env["ACTIONS_ID_TOKEN_REQUEST_URL"],headers={"Authorization":"Bearer "+env["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with build_opener(NoRedirect()).open(req,timeout=30) as response:
        require(response.status==200,"OIDC request failed")
        raw=response.read(65537)
    require(len(raw)<=65536,"OIDC response limit")
    value=json.loads(raw)["value"]
    require(isinstance(value,str) and len(value)<32768 and value.count(".")==2,"OIDC token invalid")
    return value

def native_post(token,payload):
    require(ACTIVE,"native submission inactive")
    conn=http.client.HTTPSConnection("api.github.com",timeout=30)
    try:
        conn.request("POST","/repos/"+REPO+"/pages/deployments",body=canonical(payload),headers={
            "Authorization":"Bearer "+token,"Content-Type":"application/json","Accept":"application/vnd.github+json",
            "X-GitHub-Api-Version":"2022-11-28","User-Agent":"ModernPhysics-trusted-publisher"})
        response=conn.getresponse()
        require(response.status==201 and not response.getheader("Link"),"native submission unresolved; never retry")
        raw=response.read(65537)
        require(len(raw)<=65536,"native response limit")
        return json.loads(raw)
    finally:
        conn.close()

def native_submit(intent,ih,run,token,custody,context,*,post=native_post,token_provider=oidc,bind=generic_binding,expected_generic=None):
    """The actual supported Pages POST fields; retain response immediately, no retry."""
    d,_=bind(run,token)
    require(expected_generic is None or d["id"]==expected_generic,"generic deployment changed before submission")
    answer=post(token,dict(artifact_id=intent["artifact_id"],pages_build_version=intent["publisher_sha"],oidc_token=token_provider(os.environ)))
    native=str(answer.get("id",""))
    url=answer.get("status_url")
    if url:
        prefix="https://api.github.com/repos/"+REPO+"/pages/deployments/"
        require(isinstance(url,str) and url.startswith(prefix),"unexpected native status endpoint")
        from_url=url[len(prefix):]
        require(not native or native==from_url,"conflicting native response")
        native=from_url
    receipt=dict(intent_sha256=ih,deployment_id=d["id"],pages_deployment_id=native,mode="trusted-deployment-submission",synthetic=False)
    validate_receipt(receipt,ih)
    custody.create_record("preview-retention/native-"+intent["snapshot_head"],intent["snapshot_head"],
                          dict(receipt=receipt,context=context,response_sha256=digest(canonical(answer))))
    return receipt

def native_observation(journal,head,store,ih,rh,trusted,reader):
    intent,receipt=store.read(journal,head,ih,rh,trusted)
    token=reader
    def read(p): return get(p,token)
    run=read(f'/actions/runs/{intent["run_id"]}')
    require(run.get("status")=="completed" and run.get("event")=="workflow_dispatch"
            and run.get("actor",{}).get("id")==ADMIN and run.get("triggering_actor",{}).get("id")==ADMIN,"publisher not completed")
    combined_metadata(intent,trusted,run,read(f'/actions/artifacts/{intent["artifact_id"]}'),status="completed")
    d,state=generic_binding(run,token,terminal=True,expected=receipt["deployment_id"])
    native=read("/pages/deployments/"+receipt["pages_deployment_id"])
    require("id" not in native or str(native["id"])==receipt["pages_deployment_id"],"native identity mismatch")
    status="success" if state=="success" else "failure"
    require(native.get("status")=={"success":"succeed","failure":"deployment_failed"}[status],"native outcome unresolved")
    require(read("/pages/deployments/"+receipt["pages_deployment_id"])==native
            and generic_binding(run,token,terminal=True,expected=d["id"])[1]==state
            and read(f'/actions/runs/{intent["run_id"]}')==run,"outcome changed")
    bound={**intent,"deployment_id":d["id"]}
    return assess(journal,head,bound,{**bound,"mode":"authenticated-pages-observation","status":status,"terminal":True,"conflicting":False})

def milestone_package(html,root,source,version):
    """Non-publishing main milestone build output after all existing gates."""
    import shutil
    from publish_preview import identity
    require(publishable(version),"not a publishable release")
    root.mkdir()
    record=identity(source,version,inventory(html))
    shutil.copytree(html,root/"html")
    (root/"manifest.json").write_bytes(canonical(record))
    return record

def inspect_milestone(approval,token,work,*,build_sha=None):
    from trusted_preview import extract
    from retrieve_preview_candidate import download
    from bootstrap_evidence import artifact
    require(set(approval)=={"source","run_id","attempt","artifact_id","sha256"}
            and hexid(approval["source"],40) and hexid(approval["sha256"],64)
            and all(positive(approval[k]) for k in ("run_id","attempt","artifact_id")),"exact milestone approval required")
    build_sha = build_sha or approval["source"]
    def check():
        require(get("/git/ref/heads/main",token)["object"]["sha"]==build_sha,"stale milestone source")
        r=get(f'/actions/runs/{approval["run_id"]}',token)
        require(r.get("id")==approval["run_id"] and r.get("workflow_id")==470545807
                and r.get("path")==".github/workflows/pages.yml" and r.get("head_sha")==build_sha
                and r.get("head_branch")=="main" and r.get("event")=="workflow_dispatch"
                and r.get("run_attempt")==approval["attempt"] and r.get("status")=="completed"
                and r.get("conclusion")=="success" and r.get("repository",{}).get("id")==REPOSITORY_ID
                and r.get("head_repository",{}).get("id")==REPOSITORY_ID,"milestone workflow mismatch")
        jobs=get(f'/actions/runs/{approval["run_id"]}/jobs?per_page=100',token)
        b=[j for j in jobs["jobs"] if j["name"]=="build" and j["conclusion"]=="success"]
        require(jobs["total_count"]==len(jobs["jobs"]) and len(b)==1,"incomplete milestone job evidence")
        required={"Verify explicit milestone request","Audit dependencies before chapter milestone","Validate active sources",
          "Validate release notes and interactive physics","Build book","Remove obsolete Thebe scripts from generated pages",
          "Verify deployment entry points and local media","Validate interactive controls and rendered tabs","Package verified milestone candidate","Retain milestone candidate"}
        require(required<={s["name"] for s in b[0]["steps"] if s["conclusion"]=="success"},"milestone validation stages missing")
        artifact(get(f'/actions/artifacts/{approval["artifact_id"]}',token),approval["artifact_id"],r["id"],
                 build_sha,approval["sha256"],f'milestone-candidate-{r["id"]}-{r["run_attempt"]}')
    check()
    work.mkdir()
    download(approval["artifact_id"],token,work/"archive.zip",approval["sha256"])
    record=extract(work/"archive.zip",work/"candidate")
    require(record["source"]==approval["source"] and publishable(record["version"]),"milestone candidate mismatch")
    check()
    return work/"candidate/html",record,approval

def verify_disposition(journal,token,anchor):
    rules(token)
    outcome=Custody(token).read_record(DISPOSITION_OUTCOME,BOOTSTRAP,anchor)
    require(outcome["result"]["outcome"]=="prepared-transaction-verified","disposition not verified")
    initial=Custody(token).read_record(DISPOSITION_INTENT,BOOTSTRAP,outcome["intent"])
    require(initial["approval"]==APPROVAL,"disposition authorization changed")
    tag=get("/git/ref/tags/"+TAG.removeprefix("refs/tags/"),token)
    require(tag.get("ref")==TAG and tag.get("object",{}).get("sha")==TAG_OBJECT,"disposition retention ref changed")
    require(journal.git("merge-base",CHILD,journal.head())==CHILD,"missing abandonment ancestry")
    verify_inventory(get("/git/matching-refs/tags/preview-rehearsal/",token),ACCEPTED_TAGS)
    allowed={**ACCEPTED_TAGS,TAG:TAG_OBJECT,"refs/tags/"+DISPOSITION_INTENT:outcome["intent"]["tag"],
             "refs/tags/"+DISPOSITION_OUTCOME:anchor["tag"]}
    rows=get("/git/matching-refs/tags/preview-",token)
    ids=set()
    for row in rows:
        ref=row["ref"]; sha=row["object"]["sha"]
        require(ref not in ids,"duplicate retention ref"); ids.add(ref)
        if ref in allowed: require(sha==allowed[ref],"pinned retention ref changed"); continue
        m=re.fullmatch(r"refs/tags/preview-(?:intent|retention)/(?:native-|outcome-)?([0-9a-f]{40})",ref)
        require(m is not None,"unknown retention reference")
        h=m[1]
        require(journal.git("merge-base",h,journal.head())==h and journal.state(h)["status"]=="pending","retention target not journal pending ancestor")
        t=get("/git/tags/"+sha,token)
        require(t.get("tag")==ref.removeprefix("refs/tags/") and t.get("object",{}).get("sha")==h,"retention ref not bound")
    require(set(allowed)<=ids,"missing protected reference")

def stage_publication(root,token,approval,context):
    require(ACTIVE and set(approval)=={"expected_head","preview","milestone","disposition_outcome"},"publication inactive or approval invalid")
    root.mkdir()
    transport=JournalTransport(root/"journal.git",LIVE_URL,token)
    j=transport.clone(approval["expected_head"])
    verify_disposition(j,token,approval["disposition_outcome"])
    if retained_release(approval,context):
        check_source(approval,context,token)
        preview = preview_dir = None
        milestone=inspect_milestone(approval["milestone"],token,root/"milestone",build_sha=context["publisher_sha"])
        require(milestone[1]["version"]==release_version(),"release version mismatch")
    else:
        baseline=None
        if context.get("event")=="workflow_run" and approval["milestone"] is None:
            previous=approval["expected_head"]
            require(j.state(previous)["status"] in ("committed","content-recovered"),"unresolved preview base")
            baseline=json.loads(j.git("show",previous+":publication.json"))["preview"]["source"]
            require(hexid(baseline,40),"missing retained preview source")
        preview=inspect(approval["preview"],token,root/"preview",baseline=baseline)
        preview_dir=root/"preview/candidate/html"
        milestone=inspect_milestone(approval["milestone"],token,root/"milestone") if approval["milestone"] else None
    head,anchor=stage_site(j,approval["expected_head"],preview_dir,preview,root/"tx",root,milestone,retained=approval["preview"])
    (root/"stage.json").write_bytes(canonical(dict(head=head,anchor=anchor,approval=approval,context=context)))
    return head

def official_prepare(root,token,approval,context,artifact_id):
    require(ACTIVE,"publication inactive")
    stage=json.loads((root/"stage.json").read_bytes())
    require(stage["approval"]==approval and stage["context"]==context,"stage authorization changed")
    head=stage["head"]
    j=SnapshotJournal(root/"journal.git")
    t=JournalTransport(j.repo,LIVE_URL,token)
    require(j.head()==head and pending_anchor(j,head)==stage["anchor"],"staged transaction mismatch")
    check_source(approval,context,token)
    art=get(f"/actions/artifacts/{artifact_id}",token)
    require(art.get("id")==artifact_id and re.fullmatch(r"sha256:[0-9a-f]{64}",art.get("digest","")),"native archive digest missing")
    intent=dict(repository=REPO,snapshot_head=head,anchor=stage["anchor"],production_anchor=production_anchor(j,head),
                publisher_sha=context["publisher_sha"],workflow_id=context["workflow_id"],workflow_path=context["workflow_path"],
                run_id=context["run_id"],run_attempt=1,artifact_id=artifact_id,artifact_sha256=art["digest"][7:],
                artifact_name=f'combined-pages-{context["run_id"]}-1',mode="trusted-publication-intent",synthetic=False)
    (root/"store").mkdir()
    store=IntentStore(root/"store")
    ih=pre_submission(j,head,store,intent,context,token,root/"native-archive")
    rules(token)
    t.append(approval["expected_head"],head)
    # Preserve the canonical intent and its independent tag+digest before a single POST.
    retention=PreIntentRetention(token)
    tag,bh=retention.retain_intent(j,head,store,ih,context,approval["preview"])
    require(retention.read_intent(head,tag,bh),"pre-intent missing")
    print("PRE_SUBMISSION_ANCHORS",head,ih,tag,bh,flush=True)
    require(t.head()==head,"pending journal changed before submission")
    check_source(approval,context,token)

def official_retain(root,token,approval,context):
    """Retain only after the official action and independent live-byte checks."""
    import concurrent.futures
    from collect_publication_recovery import fingerprint
    stage=json.loads((root/"stage.json").read_bytes())
    require(stage["approval"]==approval and stage["context"]==context,"stage authorization changed")
    head=stage["head"]
    j=SnapshotJournal(root/"journal.git")
    t=JournalTransport(j.repo,LIVE_URL,token)
    require(t.head()==head and j.head()==head,"pending journal changed")
    jobs=get(f'/actions/runs/{context["run_id"]}/jobs',token)["jobs"]
    steps=[s for job in jobs if job["name"]=="publish" for s in job["steps"] if s["name"]=="Deploy official Pages"]
    require(len(steps)==1 and steps[0]["conclusion"]=="success","official action success not authenticated")
    manifest=json.loads((root/"tx/publication.json").read_bytes())
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(fingerprint,sorted(manifest["site"].items())))
    require(all(x["match"] for x in rows),"live bytes differ; leave pending")
    record=dict(mode="official-action-content-verified",context=context,action_step=steps[0],
                fingerprints_sha256=digest(canonical(rows)),fingerprints=rows,native_receipt=None)
    state=j.state(head)
    rules(token)
    final=j._append(head,root/"tx",stage["anchor"],{**state,"previous":head,"status":"content-recovered","recovery":record})
    t.append(head,final)
    print("OFFICIAL_PUBLICATION_RETAINED",final,flush=True)
    return final

def reconcile_publication(root,token,approval,context):
    require(ACTIVE and set(approval) in ({"head","intent","native","retention","disposition_outcome"},{"head","intent","native","retention","disposition_outcome","outcome"}),"recovery approval invalid")
    root.mkdir()
    head=approval["head"]
    t=JournalTransport(root/"journal.git",LIVE_URL,token)
    current=get("/git/ref/heads/pages-snapshots",token)["object"]["sha"]
    j=t.clone(current)
    verify_disposition(j,token,approval["disposition_outcome"])
    if current!=head:
        require(approval.get("outcome") and j.git("rev-list","--parents","-n","1",current)==current+" "+head,"journal head changed")
        retained=Custody(token).read_record("preview-retention/outcome-"+head,head,approval["outcome"])
        observed=retained["observation"]; final=j.state(current)
        require(retained["intent"]==approval["intent"] and retained["native"]==approval["native"] and retained["retention"]==approval["retention"]
                and final["previous"]==head and final["anchor"]==observed["anchor"]
                and final["deployment_id"]==str(observed["deployment_id"])
                and final["status"]==("committed" if observed["status"]=="success" else "failed"),"final readback inconsistent")
        materialize(j,current,root/"tx")
        require(t.head()==current,"terminal journal changed")
        return current
    require(j.state(head)["status"]=="pending","not pending")
    ret=PreIntentRetention(token); ca=Custody(token)
    pre=ret.read_intent(head,approval["intent"]["tag"],approval["intent"]["sha256"])
    pre=json.loads(pre)
    native=ca.read_record("preview-retention/native-"+head,head,approval["native"])
    original=native["context"]
    require(original["publisher_sha"]==pre["intent"]["publisher_sha"] and original["workflow_id"]==pre["intent"]["workflow_id"]
            and original["workflow_path"]==PUBLISHER and original["run_id"]==pre["intent"]["run_id"]
            and original["reviewer_id"]==ADMIN,"native receipt context mismatch")
    from trusted_publisher import recover_pre_intent
    (root/"store").mkdir()
    store=IntentStore(root/"store")
    ih=pre["intent_sha256"]
    recover_pre_intent(j,head,canonical(pre),approval["intent"]["sha256"],ih,original,store,pre["candidate_approval"])
    rh=store.bind_submission(j,head,ih,native["receipt"],original)
    if approval["retention"] is None:
        # Crash after native receipt custody, before receipt bundle. Create-only, no new submission.
        tag,bh,ch=ret.retain(j,head,store,ih,rh,original)
        approval={**approval,"retention":dict(tag=tag,sha256=bh,checkpoint=ch)}
        print("RECOVERED_SUBMISSION_ANCHORS",canonical(approval["retention"]).decode(),flush=True)
    pinned=approval["retention"]
    raw=ret.retrieve(head,pinned["tag"],pinned["sha256"])
    bundle=json.loads(raw)
    require(bundle["intent"]==pre["intent"] and bundle["receipt"]==native["receipt"],"independent receipt binding mismatch")
    outcome=recover_retained(j,head,raw,pinned["sha256"],pinned["checkpoint"],original,token,observer=native_observation)
    materialize(j,head,root/"tx")
    observed={k:outcome[k] for k in ("anchor","status","deployment_id")}
    # Retain actual evidence before appending a terminal journal state.
    value=dict(observation=observed,retention=pinned,native=approval["native"],intent=approval["intent"],context=context)
    if approval.get("outcome"):
        old=ca.read_record("preview-retention/outcome-"+head,head,approval["outcome"])
        require({k:v for k,v in old.items() if k!="context"}=={k:v for k,v in value.items() if k!="context"},"retained terminal outcome changed")
    else:
        ca.create_record("preview-retention/outcome-"+head,head,value)
    rules(token)
    final=j.reconcile(head,root/"tx",observed["anchor"],observed)
    t.append(head,final)
    print("JOURNAL_OUTCOME",final,observed["status"],flush=True)
    return final

def main():
    import sys
    import trusted_publisher
    global ACTIVE
    token=os.environ["GH_TOKEN"]
    step=sys.argv[1]
    if os.environ.get("GITHUB_EVENT_NAME")=="workflow_run":
        approval,context=automatic_context(token,step)
        op="publish"
    else:
        event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())["inputs"]
        approval=json.loads(event["approval"])
        op=event["operation"]
        context=authorized_context(token,op,step,approval)
    # Process-local only, after all independent administrative guards pass.
    ACTIVE=True
    trusted_publisher.ACTIVATED=True
    root=Path(os.environ["RUNNER_TEMP"])/"activation"
    if step==op=="disposition":
        root.mkdir(); disposition(root,token,approval,context,Custody(token))
    elif step==op=="recover-disposition":
        root.mkdir(); recover_disposition(root,token,approval,context,Custody(token))
    elif step=="stage" and op=="publish":
        stage_publication(root,token,approval,context)
    elif step=="official-prepare" and op=="publish":
        official_prepare(root,token,approval,context,int(os.environ["NATIVE_ARTIFACT_ID"]))
    elif step=="official-retain" and op=="publish":
        official_retain(root,token,approval,context)
    elif step==op=="reconcile":
        reconcile_publication(root,token,approval,context)
    else:
        raise ValueError("unrecognized operation")
if __name__=="__main__":
    main()
