"""SCRATCH tests: every scenario's EXPECTED outcome (stated in scenarios.py) must be what the reference verifier yields."""

import json
from datetime import timedelta

import jsonschema
import pytest
import yaml

from scenarios import CASES, D_ART_2027, D_OLD_CONTENT, NOW, R1, RECS, head, record
from verify_status import (
    Policy,
    VerifierState,
    admit,
    canonical_digest,
    check_head,
    root_digest,
)

SCHEMA = yaml.safe_load(open("release-status.schema.yaml"))


@pytest.mark.parametrize("c", CASES, ids=[c["id"] for c in CASES])
def test_scenarios(c):
    st = VerifierState(c["state"]["high_water_sequence"], c["state"]["high_water_root"])
    pol = Policy(timedelta(hours=c["policy"]["max_age_hours"]), c["policy"]["minimum_head_sequence"])
    res = check_head(c["head"], c["records"], st, pol, NOW)
    assert res.code == c["expect_head"], c["description"]
    assert admit(c["probe"]["schema"], c["probe"]["content_digest"], res, c["records"]) == c["expect_admit"], c["description"]


def test_a_successful_head_advances_the_high_water_mark_and_blocks_a_later_replay():
    pol = Policy(timedelta(days=7), 5)
    first = check_head(head(RECS, seq=9), RECS, VerifierState(), pol, NOW)
    assert first.code == "OK" and first.state.high_water_sequence == 9
    replay = check_head(head(RECS, seq=8), RECS, first.state, pol, NOW)
    assert replay.code == "REPLAY"
    assert replay.state.high_water_sequence == 9  # a refused head never moves the mark


def test_a_refused_head_does_not_change_the_state():
    pol = Policy(timedelta(days=7), 5)
    st = VerifierState(7, root_digest(RECS))
    res = check_head(head(RECS, seq=5), RECS, st, pol, NOW)
    assert res.code == "REPLAY" and res.state is st


def test_canonical_digest_ignores_key_order():
    assert canonical_digest({"a": 1, "b": 2}) == canonical_digest({"b": 2, "a": 1})


def test_records_and_heads_satisfy_the_minimal_schema():
    jsonschema.validate(R1, {**SCHEMA, "$ref": "#/definitions/ReleaseStatus"})
    jsonschema.validate(head(RECS), {**SCHEMA, "$ref": "#/definitions/ReleaseStatusHead"})
    bad = json.loads(json.dumps(R1))
    bad.pop("reason")
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, {**SCHEMA, "$ref": "#/definitions/ReleaseStatus"})
    bad2 = json.loads(json.dumps(R1))
    bad2["subject"]["artifact"]["artifact_digest"] = "md5:abc"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad2, {**SCHEMA, "$ref": "#/definitions/ReleaseStatus"})


def test_resign_under_a_new_artifact_digest_does_not_lift_the_content_restriction():
    pol = Policy(timedelta(days=7), 5)
    res = check_head(head(RECS, seq=9), RECS, VerifierState(), pol, NOW)
    # the artifact digest of the -src2027 re-signed file is irrelevant: only the content digest is asked
    assert D_ART_2027 != R1["subject"]["artifact"]["artifact_digest"]
    assert admit("network-space", D_OLD_CONTENT, res, RECS) == "REFUSE:not-applicable"
