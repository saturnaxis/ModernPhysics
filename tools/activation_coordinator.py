"""Inactive orchestration contract. No production adapters installed."""
from deployment_evidence import require, inspect_outcome, retention_bundle
from publish_preview import canonical,digest
from live_executor import APPROVAL
from trusted_publisher import pre_submission

def disposition(approval, authority, custody, executor):
    require(approval==APPROVAL,"exact approval required")
    authority.verify(approval)
    # Create-only durable authorization, read back before any attempt.
    key=custody.create("disposition-intent",canonical(approval))
    require(custody.read(key)==canonical(approval),"authorization readback mismatch")
    result=executor(approval)
    raw=canonical(result)
    key=custody.create("disposition-outcome",raw)
    require(custody.read(key)==raw,"outcome readback mismatch")
    require(result["outcome"]=="prepared-transaction-verified","unresolved disposition")
    return result

def publish_pending(journal,previous,head,store,intent,trusted,token,work,approval,transport,retention,submit):
    require(journal.head()==head,"stale local pending")
    transport.append(previous,head)
    require(transport.head()==head,"pending remote readback mismatch")
    ih=pre_submission(journal,head,store,intent,trusted,token,work)
    tag,anchor=retention.retain_intent(journal,head,store,ih,trusted,approval)
    require(retention.read_intent(head,tag,anchor),"missing retained intent")
    require(transport.head()==head,"remote head changed")
    # No retry on submission failure; retained intent blocks replacement.
    receipt=submit(intent,ih)
    rh=store.bind_submission(journal,head,ih,receipt,trusted)
    tag,anchor,checkpoint=retention.retain(journal,head,store,ih,rh,trusted)
    return ih,rh,tag,anchor,checkpoint

def reconcile(journal,head,tx,store,ih,rh,trusted,reader,transport):
    require(transport.head()==head,"remote pending changed")
    outcome=inspect_outcome(journal,head,store,ih,rh,trusted,reader)
    observed={k:outcome[k] for k in ("anchor","status","deployment_id")}
    final=journal.reconcile(head,tx,outcome["anchor"],observed)
    transport.append(head,final)
    require(transport.head()==final,"final remote readback mismatch")
    return final
