"""SCRATCH tests: the stated outcome of every admission and rotation vector, plus the invariants of the common semantics."""

import json
from datetime import timedelta

import pytest
from admission import CLAIM_ORDER, accept_rotation, admission
from admission_scenarios import CASES, NOW, ROT_CASES
from verify_status import VerifierState, parse_ts


def run(c):
    """Run one vector through the reference admission model."""
    st = VerifierState(c["state"]["high_water_sequence"], c["state"]["high_water_root"])
    return admission(c["artifact"], c["schema"], c["records"], c["head"], c["bundle"], c["operator"], st,
                     timedelta(hours=c["policy"]["max_age_hours"]), parse_ts(c["now"]), c["time_evidence"])


@pytest.mark.parametrize("c", CASES, ids=[c["id"] for c in CASES])
def test_admission_vectors(c):
    r = run(c)
    assert (r["admitted"], r["code"]) == (c["expect"]["admitted"], c["expect"]["code"]), c["description"]
    for claim, want in c["expect"]["claims"].items():
        assert r["claims"][claim] == want, (c["description"], claim)


@pytest.mark.parametrize("c", ROT_CASES, ids=[c["id"] for c in ROT_CASES])
def test_rotation_vectors(c):
    assert accept_rotation(c["current"], c["rotation"]) == c["expect"], c["description"]


def test_invariant_admission_requires_every_claim_to_be_ok():
    for c in CASES:
        r = run(c)
        assert r["admitted"] == all(r["claims"][k] == "OK" for k in CLAIM_ORDER), c["id"]
        assert (r["code"] == "ADMIT") == r["admitted"], c["id"]


def test_invariant_the_code_is_the_highest_priority_failing_claim():
    for c in CASES:
        r = run(c)
        failing = [k for k in CLAIM_ORDER if r["claims"][k] != "OK"]
        if failing:
            assert r["code"] == r["claims"][failing[0]], c["id"]


def test_every_claim_is_evaluated_even_when_an_earlier_one_fails():
    by = {c["id"]: run(c) for c in CASES}
    assert set(by["AD13"]["claims"]) == set(CLAIM_ORDER)
    assert by["AD13"]["claims"]["authenticity"] != "OK" and by["AD13"]["claims"]["freshness"] != "OK"


def test_same_content_different_artifact_and_representation_only_differences():
    by = {c["id"]: run(c) for c in CASES}
    assert by["AD08"]["content_digest"] == by["AD09"]["content_digest"]  # same content
    assert by["AD08"]["artifact_digest"] != by["AD09"]["artifact_digest"]  # different bytes
    assert by["AD11"]["content_digest"] == by["AD01"]["content_digest"]  # representation-only difference
    assert by["AD10"]["content_digest"] != by["AD01"]["content_digest"]  # a real difference is not collapsed


def test_the_json_file_reproduces_every_vector():
    doc = json.load(open("admission-vectors.json", encoding="utf-8"))
    assert doc["admission"] == json.loads(json.dumps(CASES)) and doc["rotation"] == json.loads(json.dumps(ROT_CASES))
    for c in doc["admission"]:
        r = run(c)
        assert (r["admitted"], r["code"]) == (c["expect"]["admitted"], c["expect"]["code"]), c["id"]
    for c in doc["rotation"]:
        assert accept_rotation(c["current"], c["rotation"]) == c["expect"], c["id"]
    assert NOW  # the fixed clock is part of the vectors
