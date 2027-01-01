"""Read-only exact-source approval discovery for the isolated native rehearsal."""
import json, os, subprocess, sys, time
from pathlib import Path
from trusted_preview import api_json, BRANCH
from trusted_publisher import candidate_metadata, WORKFLOW_ID, REPOSITORY_ID

def main():
    source=os.environ["GITHUB_SHA"]
    token=os.environ["GH_TOKEN"]
    if os.environ["GITHUB_REF"]!="refs/heads/"+BRANCH or os.environ["GITHUB_EVENT_NAME"]!="push":
        raise ValueError("isolated push required")
    endpoint=f"repos/saturnaxis/ModernPhysics/actions/workflows/{WORKFLOW_ID}/runs?head_sha={source}&event=push&per_page=100"
    for _ in range(120):
        result=json.loads(subprocess.check_output(["gh","api",endpoint]))
        runs=[r for r in result["workflow_runs"] if r["head_sha"]==source and r["head_branch"]==BRANCH and r["event"]=="push"]
        if len(runs)>1:
            raise ValueError("ambiguous exact-source run")
        if runs and runs[0]["status"]=="completed":
            run=runs[0]
            if run["conclusion"]!="success":
                raise ValueError("development validation failed")
            rid=run["id"]
            run=api_json(f"/actions/runs/{rid}",token)
            name=f'preview-candidate-{rid}-{run["run_attempt"]}'
            arts=[a for a in api_json(f"/actions/runs/{rid}/artifacts",token)["artifacts"] if a["name"]==name]
            if len(arts)!=1:
                raise ValueError("missing or ambiguous candidate")
            a=arts[0]
            approval=dict(source=source,run_id=rid,attempt=run["run_attempt"],artifact_id=a["id"],sha256=a["digest"][7:])
            candidate_metadata(approval,run,a)
            Path(sys.argv[1]).write_text(json.dumps(approval))
            print(json.dumps(approval))
            return
        time.sleep(10)
    raise TimeoutError("exact development run did not complete")

if __name__=="__main__":
    main()
