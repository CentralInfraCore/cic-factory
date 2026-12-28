"""SCRATCH reference verifier for ReleaseStatus / ReleaseStatusHead (non-normative, not signed, not in any repo).

It models the consumer-side rules of the accepted direction: content-scoped applicability, a separate issuer
capability, and a head that is not only fresh but also *not replayed* and, on a verifier's first admission, anchored
by a minimum head sequence from the trust bundle. Signature verification is OUT OF SCOPE here (signing is HOLD):
records and heads are taken as already signature-checked by the caller; the canonical byte form is a placeholder.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

REQUIRED_CAPABILITY = "release-status:issue"
SKEW = timedelta(minutes=5)


def canonical_digest(obj: dict[str, Any]) -> str:
    """sha256 of a placeholder canonical form (sorted-key compact JSON); NOT the normative canonicalisation."""
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def parse_ts(value: str) -> datetime:
    """Parse an RFC 3339 UTC timestamp (`...Z`)."""
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def key_of(rec: dict[str, Any]) -> tuple[str, str]:
    """The chain key of a record: (schema, content_digest). Status is scoped to CONTENT, not to one artifact."""
    c = rec["subject"]["content"]
    return c["schema"], c["content_digest"]


def validate_record(rec: dict[str, Any], issuer_ok: Callable[[dict[str, Any]], bool] | None = None) -> str | None:
    """Return None when the record is structurally acceptable, else a reason code.

    `issuer_ok` lets the caller decide issuer authority (e.g. from a trust bundle); by default the record's own claim is compared.
    """
    try:
        if rec.get("kind") != "ReleaseStatus":
            return "INVALID_RECORD"
        if rec["status"] not in ("applicable", "restricted", "not-applicable"):
            return "INVALID_RECORD"
        if rec["status"] != "applicable" and not rec.get("reason"):
            return "INVALID_RECORD"
        for d in (rec["subject"]["content"]["content_digest"], rec["subject"]["artifact"]["artifact_digest"]):
            if not (isinstance(d, str) and d.startswith("sha256:") and len(d) == 71):
                return "INVALID_RECORD"
        if not isinstance(rec["sequence"], int) or rec["sequence"] < 1:
            return "INVALID_RECORD"
        parse_ts(rec["effective_from"])
    except (KeyError, TypeError, ValueError):
        return "INVALID_RECORD"
    ok = issuer_ok(rec) if issuer_ok else (rec.get("issuer") or {}).get("capability") == REQUIRED_CAPABILITY
    if not ok:
        return "INVALID_ISSUER"
    return None


def check_chain(records: list[dict[str, Any]], issuer_ok: Callable[[dict[str, Any]], bool] | None = None) -> str | None:
    """Per (schema, content_digest): sequence 1..n without gaps, `supersedes` = digest of the previous record."""
    chains: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for r in records:
        err = validate_record(r, issuer_ok)
        if err:
            return err
        chains.setdefault(key_of(r), []).append(r)
    for recs in chains.values():
        recs.sort(key=lambda r: r["sequence"])
        prev_digest = None
        for i, r in enumerate(recs, start=1):
            if r["sequence"] != i or r["supersedes"] != prev_digest:
                return "BAD_CHAIN"
            prev_digest = canonical_digest(r)
    return None


def root_digest(records: list[dict[str, Any]]) -> str:
    """The head's root over the ordered record digests (placeholder construction)."""
    digests = sorted(canonical_digest(r) for r in records)
    return canonical_digest({"records": digests})


@dataclass
class VerifierState:
    """What an admitting party persists: the highest head it has accepted (anti-replay high-water mark)."""

    high_water_sequence: int = 0
    high_water_root: str | None = None


@dataclass
class Policy:
    """Operator/trust-bundle policy: max head age and the minimum head sequence for a first admission."""

    max_age: timedelta = timedelta(days=7)
    minimum_head_sequence: int = 0


@dataclass
class HeadResult:
    """Outcome of a head check; `state` is the (possibly advanced) verifier state."""

    code: str
    state: VerifierState = field(default_factory=VerifierState)


def check_head(
    head: dict[str, Any] | None,
    records: list[dict[str, Any]],
    state: VerifierState,
    policy: Policy,
    now: datetime,
    issuer_ok: Callable[[dict[str, Any]], bool] | None = None,
) -> HeadResult:
    """Freshness + anti-replay + anchoring + completeness of a head. Code `OK` is the only success."""
    if head is None:
        return HeadResult("UNVERIFIED_FRESHNESS", state)
    chain_err = check_chain(records, issuer_ok)
    if chain_err:
        return HeadResult(chain_err, state)
    issued, valid_until = parse_ts(head["issued_at"]), parse_ts(head["valid_until"])
    if issued > now + SKEW:
        return HeadResult("NOT_YET_VALID", state)
    if now > valid_until:
        return HeadResult("STALE_EXPIRED", state)
    if now - issued > policy.max_age:
        return HeadResult("STALE_AGE", state)
    seq = head["sequence"]
    if state.high_water_sequence:  # a verifier that has seen a head
        if seq < state.high_water_sequence:
            return HeadResult("REPLAY", state)
        if seq == state.high_water_sequence and head["root_digest"] != state.high_water_root:
            return HeadResult("FORK", state)
    elif seq < policy.minimum_head_sequence:  # first admission: anchored by the trust bundle
        return HeadResult("UNVERIFIED_FRESHNESS", state)
    if head["record_count"] != len(records) or head["root_digest"] != root_digest(records):
        return HeadResult("ROOT_MISMATCH", state)
    return HeadResult("OK", VerifierState(seq, head["root_digest"]))


def admit(
    schema: str,
    content_digest: str,
    head_result: HeadResult,
    records: list[dict[str, Any]],
) -> str:
    """Admission decision for ANY artifact carrying `content_digest` (re-signed `-src` files included).

    ADMIT only with a valid head; absence of a record under a valid, complete head means "no restriction".
    """
    if head_result.code != "OK":
        return "FAIL_CLOSED:" + head_result.code
    mine = [r for r in records if key_of(r) == (schema, content_digest)]
    if not mine:
        return "ADMIT"
    latest = max(mine, key=lambda r: r["sequence"])
    return {"applicable": "ADMIT", "restricted": "REFUSE:restricted", "not-applicable": "REFUSE:not-applicable"}[latest["status"]]
