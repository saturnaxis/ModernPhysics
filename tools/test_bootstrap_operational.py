"""Executable operational regressions with genuine local Git receive-pack."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bootstrap_resolution as resolution
import bootstrap_operational as operational
from bootstrap_resolution import REF, TAG, git, atomic_local_push, remote_refs
from bootstrap_operational import classify, load_anchor, restore, file_digest, init
from publish_preview import canonical, digest

class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.source, self.remote = root/"source.git", root/"remote.git"
        init(self.source)
        init(self.remote)
        tree = git(self.source,"mktree",data=b"")
        def commit(message, parent=None):
            args = ["commit-tree",tree,"-m",message]
            if parent:
                args += ["-p",parent]
            return git(self.source,"-c","user.name=Test","-c","user.email=test@invalid",*args)
        self.parent = commit("pending")
        self.child = commit("prepared",self.parent)
        self.rival = commit("concurrent",self.parent)
        git(self.source,"update-ref",REF,self.child)
        git(self.source,"-c","user.name=Test","-c","user.email=test@invalid",
            "tag","-a",TAG.removeprefix("refs/tags/"),self.child,"-m","prepared")
        self.tag = git(self.source,"rev-parse",TAG)
        git(self.remote,"fetch","--no-tags",str(self.source),self.parent+":"+REF)
        git(self.remote,"fetch","--no-tags",str(self.source),self.rival+":refs/heads/rival")
        self.addCleanup(patch.stopall)
        patch.object(resolution,"BOOTSTRAP",self.parent).start()
        patch.object(operational,"BOOTSTRAP",self.parent).start()

    def refs(self):
        return remote_refs(self.source,str(self.remote))

    def send(self):
        atomic_local_push(self.source,str(self.remote),self.child,self.tag)

    def test_concurrent_branch_lease(self):
        self.assertEqual(self.refs(),{REF:self.parent})
        git(self.remote,"update-ref",REF,self.rival,self.parent)
        with self.assertRaises(subprocess.CalledProcessError):
            self.send()
        self.assertEqual(self.refs(),{REF:self.rival})

    def test_concurrent_tag_lease(self):
        self.assertEqual(self.refs(),{REF:self.parent})
        git(self.remote,"update-ref",TAG,self.rival)
        with self.assertRaises(subprocess.CalledProcessError):
            self.send()
        self.assertEqual(self.refs(),{REF:self.parent,TAG:self.rival})

    def hook_rejection(self, rejected):
        hook = self.remote/"hooks"/"update"
        hook.write_text('#!/bin/sh\nif [ "$1" = "'+rejected+'" ]; then exit 1; fi\nexit 0\n')
        hook.chmod(0o700)
        with self.assertRaises(subprocess.CalledProcessError):
            self.send()
        self.assertEqual(self.refs(),{REF:self.parent})

    def test_atomic_tag_rejection(self):
        self.hook_rejection(TAG)

    def test_atomic_branch_rejection(self):
        self.hook_rejection(REF)

    def test_atomic_success(self):
        self.send()
        self.assertEqual(self.refs(),{REF:self.child,TAG:self.tag})

    def outcome(self):
        result = classify(self.source,str(self.remote),self.child,self.tag,"a"*64)
        self.assertFalse(result["retry_authorized"])
        self.assertFalse(result["publication_authorized"])
        self.assertFalse(result["resolution_authorized"])
        return result["outcome"]

    def test_ambiguous_original_state(self):
        self.assertEqual(self.outcome(),"original-head-observed")

    def test_ambiguous_conflicting_state(self):
        git(self.remote,"update-ref",TAG,self.rival)
        self.assertEqual(self.outcome(),"conflicting-or-partial-refs")

    def test_ambiguous_exact_verified(self):
        self.send()
        with patch.object(operational,"readback") as read:
            self.assertEqual(self.outcome(),"prepared-transaction-verified")
            read.assert_called_once()

    def test_ambiguous_exact_unverified(self):
        self.send()
        with patch.object(operational,"readback",side_effect=ValueError("digest mismatch")):
            self.assertEqual(self.outcome(),"indeterminate")

    def test_ambiguous_changing_history(self):
        with patch.object(operational,"remote_refs",
                          side_effect=[{REF:self.parent},{REF:self.rival}]):
            self.assertEqual(self.outcome(),"indeterminate")

    def test_ambiguous_unreachable(self):
        with patch.object(operational,"remote_refs",side_effect=OSError("unavailable")):
            self.assertEqual(self.outcome(),"indeterminate")

class CustodyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.anchor = self.root/"anchor.json"
        self.data = dict(schema=1,mode="bootstrap-resolution-prepared-rehearsal",
            parent=operational.BOOTSTRAP,child="1"*40,tag="2"*40,retention_sha256="3"*64,
            evidence_sha256=operational.EVIDENCE_SHA,bundle_sha256=digest(b"original"),
            bundle_bytes=8,publication_authorized=False,resolution_authorized=False)

    def write(self):
        raw = canonical(self.data)
        self.anchor.write_bytes(raw)
        return digest(raw)

    def test_external_anchor_required(self):
        self.write()
        with self.assertRaisesRegex(ValueError,"independent anchor"):
            load_anchor(self.anchor,"")

    def test_anchor_tamper(self):
        sha = self.write()
        self.anchor.write_bytes(self.anchor.read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError,"anchor digest mismatch"):
            load_anchor(self.anchor,sha)

    def test_anchor_authority_rejected(self):
        self.data["resolution_authorized"] = True
        with self.assertRaisesRegex(ValueError,"identity mismatch"):
            load_anchor(self.anchor,self.write())

    def test_prepared_bytes_tampered(self):
        sha = self.write()
        (self.root/operational.BUNDLE_NAME).write_bytes(b"tampered")
        target = self.root/"fresh.git"
        with self.assertRaisesRegex(ValueError,"prepared bundle mismatch"):
            restore(self.root,self.anchor,sha,target)
        self.assertFalse(target.exists())

    def test_anchor_and_bytes_match(self):
        sha = self.write()
        bundle = self.root/operational.BUNDLE_NAME
        bundle.write_bytes(b"original")
        self.assertEqual(file_digest(bundle),(self.data["bundle_sha256"],8))
        self.assertEqual(load_anchor(self.anchor,sha),self.data)

    def test_restricted_entry_rejects_wrong_repository(self):
        retired = "refs/heads/review/bootstrap-operational-safeguards"
        for repo, ref, event in (("other/repo", "refs/heads/main", "workflow_dispatch"),
                                 ("saturnaxis/ModernPhysics", retired, "push"),
                                 ("saturnaxis/ModernPhysics", retired, "workflow_dispatch")):
            with self.subTest(ref=ref, event=event), patch.dict("os.environ", {
                    "GITHUB_ACTIONS":"true", "GITHUB_REPOSITORY":repo, "GITHUB_REF":ref,
                    "GITHUB_EVENT_NAME":event}, clear=True):
                with self.assertRaisesRegex(ValueError,"restricted GitHub"):
                    operational.restricted_context()

if __name__ == "__main__":
    unittest.main()
