from datetime import datetime, timezone
from urllib.parse import urlsplit
import re

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def stamp(value):
    need(isinstance(value,str),"missing lifecycle timestamp")
    t=datetime.fromisoformat(value.replace("Z","+00:00"))
    need(t.tzinfo is not None,"unqualified lifecycle timestamp")
    return t

def lifecycle(statuses):
    allowed={"success","waiting","pending","queued","in_progress","failure","error","inactive"}
    need(bool(statuses) and all(s.get("state") in allowed for s in statuses),"unknown lifecycle state")
    need(statuses[0]["state"]=="success","current deployment not successful")
    times=[stamp(s.get("created_at")) for s in statuses]
    need(all(a>=b for a,b in zip(times,times[1:])),"lifecycle timestamp ordering conflict")
    need(all(s["state"]!="inactive" for s in statuses),"inactive lifecycle requires independent attempt evidence")
    need(sum(s["state"]=="success" for s in statuses)==1,"multiple success transitions ambiguous")
    # Earlier failures are not silently ignored: only a separately bound retry could explain them.
    need(not any(s["state"] in ("failure","error") for s in statuses),"historical failure requires independent retry evidence")
    return times[0]

def association(run, deployment, statuses, native, source, native_id, historical_run):
    need(deployment.get("sha")==source,"deployment source mismatch")
    need(run.get("id")==historical_run and run.get("run_attempt")==1,"historical attempt mismatch")
    need(native_id==source and native.get("status")=="succeed","native identity or outcome mismatch")
    if "id" in native:
        need(str(native["id"])==native_id,"native response identity mismatch")
    start=stamp(run.get("run_started_at"))
    end=stamp(run.get("updated_at"))
    created=stamp(deployment.get("created_at"))
    success=lifecycle(statuses)
    need(start<=created<=success<=end,"deployment outside historical run window")
    # A status target must explicitly identify the historical Actions run.
    target=statuses[0].get("log_url") or statuses[0].get("target_url") or ""
    u=urlsplit(target)
    need(u.scheme=="https" and u.netloc=="github.com" and not u.query and not u.fragment and re.fullmatch(r"/saturnaxis/ModernPhysics/actions/runs/"+str(historical_run)+r"(?:/job/[0-9]+)?/?",u.path),"missing exact historical run association")
    return {"historical_run":historical_run,"attempt":1,"generic_id":deployment["id"],"native_id":native_id,"binding":"source-time-and-status-run-url","direct_native_generic_receipt":False}

def diagnostic(deployment,statuses,native):
    def fields(obj,keys):
        return {k:obj.get(k) for k in keys}
    return {"mode":"diagnostic-only","publication_authorized":False,"resolution_authorized":False,"accepted":False,
            "deployment":fields(deployment,("id","sha","ref","environment","created_at","updated_at")),
            "statuses":[fields(s,("id","state","environment","created_at","updated_at")) for s in statuses],
            "native":fields(native,("id","status"))}
