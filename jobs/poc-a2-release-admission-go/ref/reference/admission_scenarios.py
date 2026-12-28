"""SCRATCH scenario table of the admission counter-vectors: inputs and EXPECTED outcomes are stated here, never computed by the verifier."""

from __future__ import annotations

import copy
import hashlib
from datetime import datetime, timedelta, timezone

import yaml
from admission import bundle_digest
from scenarios import D_ART_FIX, D_NEW_CONTENT, head
from verify_status import REQUIRED_CAPABILITY, VerifierState, canonical_digest, root_digest

NOW = datetime(2026, 12, 5, 12, 0, 0, tzinfo=timezone.utc)
SKEW = timedelta(minutes=5)


def ts(dt):
    """RFC 3339 UTC string."""
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


BUNDLE = {
    "kind": "TrustBundle", "version": 5, "anchors": ["root-CIC"],
    "authorities": {"key-author": ["artifact:sign"], "key-cs": ["artifact:countersign"], "key-status": [REQUIRED_CAPABILITY], "key-rot": ["trust-rotation"]},
    "required_roles": ["artifact:sign", "artifact:countersign"],
    "initial_checkpoint": {"min_head_sequence": 5}, "accepted_profiles": ["cic:schema-release@1"],
    "rotation_policy": {"capability": "trust-rotation"},
}
BUNDLE["digest"] = bundle_digest(BUNDLE)
OPERATOR = {"pinned_bundle_digest": BUNDLE["digest"], "minimum_bundle_version": 4}
PAYLOAD = "metadata:\n  version: v0.1.1\nspec:\n  policy:\n    modify:\n    - OU=adapters,O=cic\n"
PAYLOAD_RESPELLED = "metadata: {version: v0.1.1}\nspec: {policy: {modify: ['OU=adapters,O=cic']}}\n"  # same parsed content, different bytes
PAYLOAD_OTHER = "metadata:\n  version: v0.1.1\nspec:\n  policy:\n    modify:\n    - O=cic\n"  # different content
NOT_AFTER = ts(NOW + timedelta(days=26))


def content_digest_of(payload):
    """Content identity of a payload (digest of the parsed spec)."""
    return canonical_digest({"spec": yaml.safe_load(payload)["spec"]})


def artifact_digest_of(payload):
    """Artifact identity of a payload (digest of the exact bytes)."""
    return "sha256:" + hashlib.sha256(payload.encode()).hexdigest()


def signature(payload, role, signer, *, chain=("leaf", "root-CIC"), sig_ok=True, signs=None, not_after=NOT_AFTER):
    """An abstract signature over the artifact bytes."""
    return {"role": role, "signer": signer, "chain": list(chain), "signs": signs or artifact_digest_of(payload), "sig_ok": sig_ok, "cert_not_after": not_after}


def artifact(payload=PAYLOAD, signatures=None):
    """An artifact: its exact payload text and its signatures (author and countersign by default)."""
    return {"payload": payload, "signatures": signatures if signatures is not None else [signature(payload, "artifact:sign", "key-author"), signature(payload, "artifact:countersign", "key-cs")]}


def status_record(content_payload=PAYLOAD, seq=1, status="not-applicable", supersedes=None, key="key-status"):
    """A ReleaseStatus record for the content of `content_payload`."""
    r = {
        "kind": "ReleaseStatus",
        "subject": {"content": {"schema": "network-space", "content_version": "v0.1.0", "content_digest": content_digest_of(content_payload)},
                    "artifact": {"file": "network-space.v0.1.0-src2026.yaml", "artifact_digest": artifact_digest_of(content_payload), "build_hash": "x"}},
        "status": status, "effective_from": ts(NOW - timedelta(days=3)), "sequence": seq, "supersedes": supersedes, "issuer": {"key": key},
    }
    if status != "applicable":
        r["reason"] = {"class": "security-finding", "id": "REG-2026-001", "summary": "wider than intended"}
        r["replacement"] = {"content_version": "v0.1.1", "content_digest": D_NEW_CONTENT, "artifact_digest": D_ART_FIX}
    return r


def case(cid, desc, *, art=None, records=(), hd="auto", bundle=None, operator=None, state=None, max_age_hours=168, now=NOW, evidence=None,
         expect_admitted, expect_code, expect_claims=None):
    """One admission scenario with its stated verdict, diagnostic code and (optionally) per-claim expectations."""
    recs = list(records)
    bundle = bundle or BUNDLE
    state = state or VerifierState()
    if hd == "auto":
        hd = head(recs, seq=9)
    return {
        "id": cid, "description": desc, "artifact": art or artifact(), "schema": "network-space", "records": recs, "head": hd,
        "bundle": bundle, "operator": operator or OPERATOR,
        "state": {"high_water_sequence": state.high_water_sequence, "high_water_root": state.high_water_root},
        "policy": {"max_age_hours": max_age_hours}, "now": ts(now), "time_evidence": evidence,
        "expect": {"admitted": expect_admitted, "code": expect_code, "claims": expect_claims or {}},
    }


def with_bundle(**over):
    """A copy of the base bundle with `over` applied and its digest recomputed."""
    b = copy.deepcopy(BUNDLE)
    b.update(over)
    b["digest"] = bundle_digest(b)
    return b


def pinned(b):
    """An operator that pins bundle `b`."""
    return {"pinned_bundle_digest": b["digest"], "minimum_bundle_version": OPERATOR["minimum_bundle_version"]}


FRESH = head([], seq=9)
NA = status_record()
OK_APPLICABLE = {"bundle": "OK", "authenticity": "OK", "identity": "OK", "freshness": "OK", "applicability": "OK"}
CASES = [
    case("AD01", "baseline: authentic, identified, fresh, no restriction -> admitted", expect_admitted=True, expect_code="ADMIT", expect_claims=OK_APPLICABLE),
    # ---- trust anchor, signature, capability
    case("AD02", "TRUST ANCHOR: a root embedded in the artifact is not enough (not in the operator-pinned bundle)", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", chain=("leaf", "root-EMBEDDED")), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="UNTRUSTED_ANCHOR", expect_claims={"authenticity": "UNTRUSTED_ANCHOR"}),
    case("AD03", "SIGNATURE: modified content after signing is refused (the signed digest no longer matches the bytes)", art=artifact(PAYLOAD_OTHER, [
        signature(PAYLOAD, "artifact:sign", "key-author"), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="SIGNATURE_INVALID", expect_claims={"authenticity": "SIGNATURE_INVALID"}),
    case("AD04", "SIGNATURE: a signature value that does not verify is refused", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", sig_ok=False), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="SIGNATURE_INVALID"),
    case("AD05", "CAPABILITY: a signer without the artifact:sign capability is refused", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-cs"), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="SIGNER_NOT_AUTHORIZED"),
    case("AD06", "SIGNATURE: a missing required countersignature is refused", art=artifact(signatures=[signature(PAYLOAD, "artifact:sign", "key-author")]),
        expect_admitted=False, expect_code="SIGNATURE_MISSING"),
    case("AD07", "CAPABILITY: a status record from an issuer key the BUNDLE does not authorise is refused (the record's own claim is irrelevant)",
        records=[status_record(key="key-author")], hd=head([status_record(key="key-author")]), expect_admitted=False, expect_code="INVALID_ISSUER"),
    # ---- content identity
    case("AD08", "IDENTITY: same content, re-signed with different bytes, is still refused when the CONTENT is not-applicable",
        art=artifact(PAYLOAD_RESPELLED), records=[NA], hd=head([NA]), expect_admitted=False, expect_code="REFUSE:not-applicable",
        expect_claims={"identity": "OK", "applicability": "REFUSE:not-applicable"}),
    case("AD09", "IDENTITY: the original bytes are refused for the same content", records=[NA], hd=head([NA]), expect_admitted=False, expect_code="REFUSE:not-applicable"),
    case("AD10", "IDENTITY: different content is not caught by the old content's restriction", art=artifact(PAYLOAD_OTHER), records=[NA], hd=head([NA]),
        expect_admitted=True, expect_code="ADMIT"),
    case("AD11", "CANONICALIZATION: a representation-only difference (flow vs block style) keeps the content identity (admitted, no restriction)",
        art=artifact(PAYLOAD_RESPELLED), expect_admitted=True, expect_code="ADMIT"),
    case("AD12", "CANONICALIZATION: an unparsable payload has no determinable content identity", art=artifact("spec: [unclosed", [
        signature("spec: [unclosed", "artifact:sign", "key-author"), signature("spec: [unclosed", "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="CONTENT_DIGEST_UNDETERMINED", expect_claims={"authenticity": "OK", "identity": "CONTENT_DIGEST_UNDETERMINED", "applicability": "UNEVALUABLE"}),
    # ---- deterministic diagnostic priority with several simultaneous faults
    case("AD13", "PRIORITY: stale bundle + invalid signature + stale head: the bundle is the first diagnostic", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", sig_ok=False), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        bundle=with_bundle(version=3), operator={"pinned_bundle_digest": with_bundle(version=3)["digest"], "minimum_bundle_version": 4},
        hd=head([], issued=NOW - timedelta(days=9), valid_until=NOW + timedelta(days=1)), expect_admitted=False, expect_code="BUNDLE_STALE",
        expect_claims={"bundle": "BUNDLE_STALE", "authenticity": "SIGNATURE_INVALID", "freshness": "STALE_AGE"}),
    case("AD14", "PRIORITY: invalid signature + stale head + not-applicable: authenticity first, every claim still evaluated", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", sig_ok=False), signature(PAYLOAD, "artifact:countersign", "key-cs")]), records=[NA],
        hd=head([NA], issued=NOW - timedelta(days=9), valid_until=NOW + timedelta(days=1)), expect_admitted=False, expect_code="SIGNATURE_INVALID",
        expect_claims={"authenticity": "SIGNATURE_INVALID", "freshness": "STALE_AGE", "applicability": "UNEVALUABLE"}),
    case("AD15", "PRIORITY: stale head + not-applicable content: freshness before applicability", records=[NA],
        hd=head([NA], issued=NOW - timedelta(days=9), valid_until=NOW + timedelta(days=1)), expect_admitted=False, expect_code="STALE_AGE",
        expect_claims={"freshness": "STALE_AGE", "applicability": "UNEVALUABLE"}),
    case("AD16", "INVARIANT: the diagnostic code never turns a failing claim into success (a failing claim means not admitted)", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author"), signature(PAYLOAD, "artifact:countersign", "key-cs", sig_ok=False)]),
        expect_admitted=False, expect_code="SIGNATURE_INVALID"),
    # ---- time boundaries (freshness)
    case("AD17", "TIME: valid_until == now is still valid", hd=head([], valid_until=NOW), expect_admitted=True, expect_code="ADMIT"),
    case("AD18", "TIME: valid_until one second before now is expired", hd=head([], valid_until=NOW - timedelta(seconds=1), issued=NOW - timedelta(hours=1)),
        expect_admitted=False, expect_code="STALE_EXPIRED"),
    case("AD19", "TIME: age == max_age is still fresh", hd=head([], issued=NOW - timedelta(hours=168), valid_until=NOW + timedelta(days=1)), expect_admitted=True, expect_code="ADMIT"),
    case("AD20", "TIME: age one second over max_age is stale", hd=head([], issued=NOW - timedelta(hours=168, seconds=1), valid_until=NOW + timedelta(days=1)),
        expect_admitted=False, expect_code="STALE_AGE"),
    case("AD21", "TIME: issued exactly at now + clock skew is accepted", hd=head([], issued=NOW + SKEW, valid_until=NOW + timedelta(days=2)), expect_admitted=True, expect_code="ADMIT"),
    case("AD22", "TIME: issued one second beyond the skew is not yet valid", hd=head([], issued=NOW + SKEW + timedelta(seconds=1), valid_until=NOW + timedelta(days=2)),
        expect_admitted=False, expect_code="NOT_YET_VALID"),
    # ---- certificate time (authenticity)
    case("AD23", "CERT TIME: a certificate not yet expired needs no time evidence", expect_admitted=True, expect_code="ADMIT"),
    case("AD24", "CERT TIME: an expired certificate without time evidence is UNVERIFIED_TIME", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", not_after=ts(NOW - timedelta(days=1))), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        expect_admitted=False, expect_code="UNVERIFIED_TIME"),
    case("AD25", "CERT TIME: time evidence from before the expiry makes the historical signature verifiable", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", not_after=ts(NOW - timedelta(days=1))), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        evidence={"key-author": ts(NOW - timedelta(days=30))}, expect_admitted=True, expect_code="ADMIT"),
    case("AD26", "CERT TIME: time evidence from after the expiry is refused", art=artifact(signatures=[
        signature(PAYLOAD, "artifact:sign", "key-author", not_after=ts(NOW - timedelta(days=10))), signature(PAYLOAD, "artifact:countersign", "key-cs")]),
        evidence={"key-author": ts(NOW - timedelta(days=2))}, expect_admitted=False, expect_code="CERT_EXPIRED_AS_OF"),
    # ---- bootstrap
    case("AD27", "BOOTSTRAP: a stale first trust bundle (below the operator's minimum version) is refused", bundle=with_bundle(version=3),
        operator={"pinned_bundle_digest": with_bundle(version=3)["digest"], "minimum_bundle_version": 4}, expect_admitted=False, expect_code="BUNDLE_STALE"),
    case("AD28", "BOOTSTRAP: a bundle that is not pinned by the operator is refused (a bundle does not authenticate itself)",
        bundle=with_bundle(anchors=["root-CIC", "root-ATTACKER"]), operator=OPERATOR, expect_admitted=False, expect_code="BUNDLE_NOT_PINNED"),
    case("AD29", "BOOTSTRAP: first admission with head sequence == the bundle's minimum is accepted", hd=head([], seq=5), expect_admitted=True, expect_code="ADMIT"),
    case("AD30", "BOOTSTRAP: first admission with head sequence one below the minimum is UNVERIFIED_FRESHNESS", hd=head([], seq=4),
        expect_admitted=False, expect_code="UNVERIFIED_FRESHNESS"),
    case("AD31", "BOOTSTRAP: a later head below the verifier's high-water mark is a replay even if above the bundle minimum", hd=head([], seq=6),
        state=VerifierState(8, root_digest([])), expect_admitted=False, expect_code="REPLAY"),
    case("AD32", "CHAIN: a duplicated sequence number breaks the chain", records=[NA, status_record(seq=1, status="applicable")], hd=head([NA, status_record(seq=1, status="applicable")]),
        expect_admitted=False, expect_code="BAD_CHAIN"),
    case("AD33", "SCOPE: records of another schema do not restrict this artifact", records=[{**NA, "subject": {**NA["subject"], "content": {**NA["subject"]["content"], "schema": "subnet"}}}],
        hd=head([{**NA, "subject": {**NA["subject"], "content": {**NA["subject"]["content"], "schema": "subnet"}}}]), expect_admitted=True, expect_code="ADMIT"),
]


def rot_case(cid, desc, rotation, expect):
    """A trust-rotation scenario against the base bundle."""
    return {"id": cid, "description": desc, "current": BUNDLE, "rotation": rotation, "expect": expect}


def rotation(new_bundle, *, by="key-rot", sig_ok=True, signs=None):
    """A rotation proposal: the new bundle, who authorises it, and an abstract signature over its digest."""
    return {"new_bundle": new_bundle, "authorized_by": by, "sig_ok": sig_ok, "signs": signs or new_bundle["digest"]}


ROT_CASES = [
    rot_case("RT01", "an authorised rotation to a newer bundle is accepted", rotation(with_bundle(version=6, anchors=["root-CIC", "root-NEW"])), "OK"),
    rot_case("RT02", "an unauthorised key cannot swap a trust anchor", rotation(with_bundle(version=6, anchors=["root-ATTACKER"]), by="key-author"), "UNAUTHORIZED_ROTATION"),
    rot_case("RT03", "a rotation whose signature does not verify is refused", rotation(with_bundle(version=6), sig_ok=False), "UNAUTHORIZED_ROTATION"),
    rot_case("RT04", "a rotation signed over a different bundle is refused", rotation(with_bundle(version=6), signs="sha256:" + "00" * 32), "UNAUTHORIZED_ROTATION"),
    rot_case("RT05", "a rotation to an older bundle is a downgrade", rotation(with_bundle(version=4)), "ROTATION_DOWNGRADE"),
    rot_case("RT06", "a rotation to the same version is not an advance", rotation(with_bundle(version=5, anchors=["root-CIC", "root-X"])), "ROTATION_DOWNGRADE"),
    rot_case("RT07", "a rotation that removes every anchor is refused", rotation(with_bundle(version=6, anchors=[])), "ROTATION_EMPTY_ANCHORS"),
]
