#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""test_objreq_map.py - the positive and negative vectors of cic-object-request-map/1 reproduce under the reference map."""
import json
import os
import unittest

import objreq_map as M

HERE = os.path.dirname(os.path.abspath(__file__))
VECTORS = json.load(open(os.path.join(HERE, "vectors", "object-request-map-v1.json"), encoding="utf-8"))


class Vectors(unittest.TestCase):
    """Every vector is reproduced exactly; every negative vector is refused."""

    def test_the_map_id_is_the_contract_id(self):
        """The vector file names the map it belongs to."""
        self.assertEqual(VECTORS["map"], M.MAP_ID)

    def test_positive_vectors_reproduce(self):
        """Intent, plan, observation paths and plan paths equal the recorded ones."""
        self.assertEqual(len(VECTORS["positive"]), 8)
        for v in VECTORS["positive"]:
            intent, plan, leaves = M.map_object(v["schema"], v["projection"])
            got = {"intent": intent, "plan": plan, "leaf_paths": leaves, "plan_paths": M.plan_paths(v["schema"], v["projection"])}
            self.assertEqual(got, v["expect"], v["id"])

    def test_the_canonical_bytes_are_reproduced(self):
        """The canonical document of every positive vector is the one the Go implementation must reproduce byte for byte."""
        for v in VECTORS["positive"]:
            intent, plan, leaves = M.map_object(v["schema"], v["projection"])
            self.assertEqual(M.canonical(intent, plan, leaves, M.plan_paths(v["schema"], v["projection"])), v["canonical"], v["id"])

    def test_negative_vectors_are_refused(self):
        """A shape or a field the map does not cover is an error, never a partial request."""
        self.assertEqual(len(VECTORS["negative"]), 10)
        for v in VECTORS["negative"]:
            with self.assertRaises((ValueError, KeyError), msg=v["id"]):
                M.map_object(v["schema"], v["projection"])

    def test_an_omitted_list_is_not_in_the_plan_and_an_empty_one_is(self):
        """The omitted list means no expectation (not in the plan); the explicit empty list and the declared absence are in the plan."""
        by = {v["id"]: v for v in VECTORS["positive"]}
        omitted = by["keyed.minimal-omits-the-optional-fields-with-no-default"]["expect"]["plan"]["collections"]
        empty = by["keyed.explicit-empty-list-is-a-field-with-no-elements"]["expect"]["plan"]["collections"]
        absent = by["keyed.authored-absent-is-present-without-a-value"]["expect"]["plan"]["collections"]
        self.assertEqual(omitted, [])
        self.assertEqual([c["path"] for c in empty], ["$.routes"])
        self.assertEqual([c["path"] for c in absent], ["$.routes"])


if __name__ == "__main__":
    unittest.main()
