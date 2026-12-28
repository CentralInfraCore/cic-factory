"""SCRATCH reference model of the common release-admission semantics (A1..A4); non-normative, not production, not signed.

Cryptography is ABSTRACT here: a signature is modelled as {role, signer, chain, signs, sig_ok, cert_not_after}, where `signs` is the
digest the signer signed and `sig_ok` stands for "the signature value verifies under the signer's key". The model exists to pin the
SEMANTICS (what must hold, which claim fails, which code is the diagnostic one), not to verify real signatures.

Invariant: the admission succeeds ONLY IF every mandatory claim is OK. The returned `code` is a deterministic DIAGNOSTIC (the
highest-priority failing claim); it never replaces the full requirement. All claims are evaluated independently where their inputs permit,
so the logical priority is NOT the call order of the functions below.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from typing import Any

import yaml
from verify_status import (
    REQUIRED_CAPABILITY,
    Policy,
    VerifierState,
    admit,
    canonical_digest,
    check_head,
    parse_ts,
)

CLAIM_ORDER = ("bundle", "authenticity", "identity", "freshness", "applicability")
ARTIFACT_SIGN_ROLES_ORDER = ("SIGNATURE_MISSING", "SIGNER_NOT_AUTHORIZED", "UNTRUSTED_ANCHOR", "SIGNATURE_INVALID", "UNVERIFIED_TIME", "CERT_EXPIRED_AS_OF")
ROTATION_CAPABILITY = "trust-rotation"


def bundle_digest(bundle: dict[str, Any]) -> str:
    """Digest of a trust bundle over everything except its own `digest` field (placeholder canonical form)."""
    return canonical_digest({k: v for k, v in bundle.items() if k != "digest"})


def bundle_claim(bundle: dict[str, Any], operator: dict[str, Any]) -> str:
    """The trust bundle must come from the OPERATOR trust domain: pinned by digest there, and not older than the operator's minimum.

    A bundle never authenticates itself with the roots it carries.
    """
    if bundle_digest(bundle) != operator["pinned_bundle_digest"]:
        return "BUNDLE_NOT_PINNED"
    if bundle["version"] < operator["minimum_bundle_version"]:
        return "BUNDLE_STALE"
    return "OK"


def authenticity_claim(artifact: dict[str, Any], bundle: dict[str, Any], now: datetime, time_evidence: dict[str, str] | None) -> str:
    """A1: every required role is signed by an authorised signer, chained to an anchor of the (operator-pinned) bundle, over the artifact bytes."""
    digest = "sha256:" + hashlib.sha256(artifact["payload"].encode()).hexdigest()
    for role in bundle["required_roles"]:
        sigs = [s for s in artifact["signatures"] if s["role"] == role]
        if not sigs:
            return "SIGNATURE_MISSING"
        s = sigs[0]
        if role not in bundle["authorities"].get(s["signer"], []):
            return "SIGNER_NOT_AUTHORIZED"
        if not s["chain"] or s["chain"][-1] not in bundle["anchors"]:
            return "UNTRUSTED_ANCHOR"  # a root embedded in the artifact is not enough
        if s["signs"] != digest or not s["sig_ok"]:
            return "SIGNATURE_INVALID"
        not_after = parse_ts(s["cert_not_after"])
        if now > not_after:
            evidence = (time_evidence or {}).get(s["signer"])
            if evidence is None:
                return "UNVERIFIED_TIME"  # no trustworthy time evidence: the historical claim is not verified
            if parse_ts(evidence) > not_after:
                return "CERT_EXPIRED_AS_OF"
    return "OK"


def identity_claim(artifact: dict[str, Any]) -> tuple[str | None, str | None, str]:
    """A2: content identity (digest of the parsed `spec`) and artifact identity (digest of the exact bytes)."""
    artifact_digest = "sha256:" + hashlib.sha256(artifact["payload"].encode()).hexdigest()
    try:
        content = yaml.safe_load(artifact["payload"])["spec"]
    except Exception:  # noqa: BLE001 -- any failure to parse is "undetermined"
        return None, artifact_digest, "CONTENT_DIGEST_UNDETERMINED"
    return canonical_digest({"spec": content}), artifact_digest, "OK"


def issuer_authorised(bundle: dict[str, Any]):
    """Issuer authority comes from the TRUST BUNDLE (what it grants the issuer key), never from what a record claims about itself."""
    return lambda rec: REQUIRED_CAPABILITY in bundle["authorities"].get((rec.get("issuer") or {}).get("key"), [])


def admission(
    artifact: dict[str, Any], schema: str, records: list[dict[str, Any]], head: dict[str, Any] | None, bundle: dict[str, Any],
    operator: dict[str, Any], state: VerifierState, policy_max_age: timedelta, now: datetime, time_evidence: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Evaluate every claim independently, then derive the verdict. `admitted` is True only if ALL claims are OK."""
    claims: dict[str, str] = {"bundle": bundle_claim(bundle, operator)}
    claims["authenticity"] = authenticity_claim(artifact, bundle, now, time_evidence)
    content_digest, artifact_digest, claims["identity"] = identity_claim(artifact)
    recs = records
    hr = check_head(head, recs, state, Policy(policy_max_age, bundle["initial_checkpoint"]["min_head_sequence"]), now, issuer_authorised(bundle))
    claims["freshness"] = hr.code
    if hr.code != "OK":
        claims["applicability"] = "UNEVALUABLE"
    elif content_digest is None:
        claims["applicability"] = "UNEVALUABLE"
    else:
        verdict = admit(schema, content_digest, hr, recs)
        claims["applicability"] = "OK" if verdict == "ADMIT" else verdict
    failing = [c for c in CLAIM_ORDER if claims[c] != "OK"]
    return {
        "admitted": not failing,
        "code": "ADMIT" if not failing else claims[failing[0]],
        "claims": claims,
        "content_digest": content_digest,
        "artifact_digest": artifact_digest,
        "state": hr.state,
    }


def accept_rotation(current: dict[str, Any], rotation: dict[str, Any]) -> str:
    """A new bundle is accepted only through the CURRENT bundle's rotation policy: an authorised key, a valid signature, no downgrade."""
    if ROTATION_CAPABILITY not in current["authorities"].get(rotation["authorized_by"], []):
        return "UNAUTHORIZED_ROTATION"
    if not rotation["sig_ok"] or rotation["signs"] != bundle_digest(rotation["new_bundle"]):
        return "UNAUTHORIZED_ROTATION"
    if rotation["new_bundle"]["version"] <= current["version"]:
        return "ROTATION_DOWNGRADE"
    if not rotation["new_bundle"]["anchors"]:
        return "ROTATION_EMPTY_ANCHORS"
    return "OK"
