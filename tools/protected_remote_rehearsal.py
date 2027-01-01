"""Authorized one-shot protected rehearsal, never targets live refs."""
import base64, json, os, subprocess, tempfile
from pathlib import Path
from bootstrap_operational import hosted_prepare, restore, init
from bootstrap_resolution import git, BOOTSTRAP, LIVE_URL, TAG, verify_child, decode, require
from bootstrap_abandonment import get
from publish_preview import canonical, digest
from remote_transport_plan import refs, atomic_plan

CASES=("success","stale","existing","partial")
MAIN="f9a4871382b4b6a93485c6f2b88296ebc3e2486d"
DEV="57fe0f4121c52db06dd232616b29f1a81625cb32"

def observe(repo, case):
    return dict((ref,sha) for sha,ref in
        (line.split("\t") for line in git(repo,"ls-remote","--refs",LIVE_URL,*refs(case)).splitlines()))

def guard(token):
    require(get("/git/ref/heads/pages-snapshots",token)["object"]["sha"]==BOOTSTRAP,"journal changed")
    require(get("/git/ref/heads/main",token)["object"]["sha"]==MAIN,"main changed")
    require(get("/git/ref/heads/development/focused/chapter04-validation",token)["object"]["sha"]==DEV,"development changed")
    require(get("/actions/workflows/pages.yml",token)["state"]=="disabled_manually","production enabled")

ADMIN_EVIDENCE = [{"id":30926023,"enforcement":"active","bypass_actors":[],"conditions":{"ref_name":{"exclude":[],"include":["refs/heads/pages-snapshots","refs/heads/review/atomic-transport-19-05-success","refs/heads/review/atomic-transport-19-05-stale","refs/heads/review/atomic-transport-19-05-existing","refs/heads/review/atomic-transport-19-05-partial"]}},"rules":[{"type":"deletion"},{"type":"non_fast_forward"}]},{"id":30925886,"enforcement":"active","bypass_actors":[],"conditions":{"ref_name":{"exclude":[],"include":["refs/tags/preview-rehearsal/**/*","refs/tags/preview-intent/**/*","refs/tags/preview-retention/**/*","refs/tags/preview-rehearsal/*","refs/tags/preview-intent/*","refs/tags/preview-retention/*"]}},"rules":[{"type":"deletion"},{"type":"non_fast_forward"},{"type":"update"}]}]

def compare_rules(runtime, approved):
    require(approved["bypass_actors"] == [], "administrative bypass evidence missing")
    for key in ("id","enforcement","conditions","rules"):
        require(runtime.get(key)==approved[key],"runtime ruleset mismatch: "+key)
    if "bypass_actors" in runtime:
        require(runtime["bypass_actors"]==approved["bypass_actors"],"runtime bypass mismatch")

def rules(token):
    b=get("/rulesets/30926023",token); t=get("/rulesets/30925886",token)
    for rule, approved in zip((b,t),ADMIN_EVIDENCE):
        if rule["id"]==30926023:
            approved=json.loads(json.dumps(approved))
            actual=set(rule["conditions"]["ref_name"]["include"])
            original=set(approved["conditions"]["ref_name"]["include"])
            require({"refs/heads/pages-snapshots"}<=actual<=original,"journal coverage mismatch")
            approved["conditions"]["ref_name"]["include"]=[x for x in approved["conditions"]["ref_name"]["include"] if x in actual]
        compare_rules(rule,approved)
        require(rule["enforcement"]=="active" and not rule["conditions"]["ref_name"]["exclude"],"ruleset mismatch")
    require("refs/heads/pages-snapshots" in b["conditions"]["ref_name"]["include"],"journal coverage mismatch")
    require({x["type"] for x in b["rules"]}=={"deletion","non_fast_forward"},"branch rules mismatch")
    require({x["type"] for x in t["rules"]}=={"deletion","non_fast_forward","update"} and "refs/tags/preview-rehearsal/*" in t["conditions"]["ref_name"]["include"],"tag rules mismatch")

def run():
    raise ValueError("Protected remote rehearsal closed by author acceptance; no further writes")
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REPOSITORY")=="saturnaxis/ModernPhysics" and os.environ.get("GITHUB_REF")=="refs/heads/review/live-preview-publication" and os.environ.get("GITHUB_EVENT_NAME")=="push" and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","unauthorized context")
    require(subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==os.environ["GITHUB_SHA"],"checkout mismatch")
    token=os.environ["GH_TOKEN"]
    guard(token); rules(token)
    root=Path(os.environ["RUNNER_TEMP"])/"protected-transport"
    root.mkdir()
    (root/"administrative-rulesets.json").write_bytes(canonical(ADMIN_EVIDENCE))
    h=hosted_prepare(token,root/"objects",root/"anchor")
    repo=root/"source.git"
    a=restore(root/"objects",root/"anchor/anchor.json",h,repo)
    require(all(not observe(repo,c) for c in CASES),"rehearsal refs already exist; no retry")
    raw=subprocess.check_output(["git","--git-dir",str(repo),"cat-file","tag",a["tag"]]).split(b"\n\n",1)[1]
    require(digest(raw[:-1])==a["retention_sha256"],"retention mismatch")
    bundle=json.loads(raw)
    decode(canonical(bundle["evidence"]))
    verify_child(repo,a["child"],bundle["state"])
    # Scoped credential, never printed or stored in git config.
    os.environ.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
        GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode(),
        GIT_TERMINAL_PROMPT="0")
    report=[]
    for case in CASES:
        guard(token); rules(token)
        b,t=refs(case)
        name=t.removeprefix("refs/tags/")
        git(repo,"-c","user.name=ModernPhysics rehearsal","-c","user.email=rehearsal@invalid","tag","-a",name,a["child"],"--cleanup=verbatim","-F","-",data=raw)
        proposed=git(repo,"rev-parse",t)
        # Seed only authorized refs. Existing/partial tags are distinct annotated objects.
        seed=a["child"] if case=="stale" else BOOTSTRAP
        target=a["child"]
        if case=="stale":
            target=git(repo,"-c","user.name=ModernPhysics rehearsal","-c","user.email=rehearsal@invalid","commit-tree",git(repo,"rev-parse",seed+"^{tree}"),"-p",seed,"-m","Stale lease forward rehearsal")
            require(git(repo,"rev-list","--parents","-n","1",target)==target+" "+seed,"stale target not forward")
        args=["git","--git-dir",str(repo),"push","--atomic","--force-with-lease="+b+":",LIVE_URL,seed+":"+b]
        oldtag=None
        if case in ("existing","partial"):
            oldtag=a["tag"]
            args[5:5]=["--force-with-lease="+t+":"]
            args.append(oldtag+":"+t)
        require(subprocess.run(args,check=False).returncode==0,"seed failed; stop without retry")
        before={b:seed}
        if oldtag: before[t]=oldtag
        require(observe(repo,case)==before,"seed readback mismatch")
        cmd=atomic_plan(case,BOOTSTRAP,target,proposed,expected_tag=oldtag if case=="partial" else "")
        cmd[1:1]=["--git-dir",str(repo)]
        (root/(case+"-intent.json")).write_bytes(canonical(dict(before=before,expected_branch=BOOTSTRAP,target=target,tag=proposed,expected_tag=oldtag if case=="partial" else "")))
        p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        after=observe(repo,case)
        (root/(case+"-observation.json")).write_bytes(canonical(dict(after=after,exit_code=p.returncode,diagnostic=p.stdout)))
        if case=="success":
            require(p.returncode==0 and after=={b:a["child"],t:proposed},"success mismatch")
            fresh=root/"fresh.git"; init(fresh)
            git(fresh,"fetch","--no-tags",LIVE_URL,b+":"+b,t+":"+t)
            require(git(fresh,"rev-parse",b)==a["child"] and git(fresh,"rev-parse",t)==proposed and git(fresh,"rev-parse",t+"^{}")==a["child"],"fresh identity mismatch")
            verify_child(fresh,a["child"],bundle["state"])
            recovered=subprocess.check_output(["git","--git-dir",str(fresh),"cat-file","tag",proposed]).split(b"\n\n",1)[1]
            require(recovered==raw and observe(repo,case)==after,"fresh evidence mismatch")
        else:
            require(p.returncode!=0 and after==before,"atomic rejection mismatch")
            if case in ("stale","existing"):
                require("stale info" in p.stdout.lower(),"lease rejection not established")
            if case=="partial":
                require("protected" in p.stdout.lower() or "rule" in p.stdout.lower() or "gh013" in p.stdout.lower(),"server rule rejection not established")
        report.append(dict(case=case,before=before,after=after,exit_code=p.returncode,diagnostic=p.stdout))
        (root/"result.json").write_bytes(canonical(dict(cases=report,anchor_sha256=h,publication_authorized=False,resolution_authorized=False)))
        guard(token)
    print("PROTECTED_ATOMIC_REHEARSAL",digest((root/"result.json").read_bytes()))
if __name__=="__main__": run()
