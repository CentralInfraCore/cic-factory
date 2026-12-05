#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""Verify the four archived full acceptance packages, each by the o1verify command in a container without network.

usage: verify_packages.py <relay-scripts-dir> <packages-dir> <o1verify-binary> <image>

The checks are those of the Relay's wp4_verify_packages.py at the baseline commit. The verifier reads the time of this
machine: the synthetic signers of the packages are authorised until 2027-01-01T00:00:00Z.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))

import wp4_verify_packages as wp4


def main():
    """Judge each package and the two refused changes of it."""
    packages, binary, image = (
        pathlib.Path(sys.argv[2]).resolve(),
        pathlib.Path(sys.argv[3]).resolve(),
        sys.argv[4],
    )
    for name in wp4.FULL:
        package = packages / name
        code, doc = wp4.verify(package, binary, image)
        result = doc["result"]
        mandatory = [c for c in result["claims"] if c["mandatory"]]
        wp4.expect(
            f"{name}: verified, every mandatory claim established, full acceptance",
            (code, result["evidence_verdict"], result["full_acceptance"])
            == (0, "VERIFIED", "ACCEPTED")
            and all(c["status"] == "ESTABLISHED" for c in mandatory)
            and len(mandatory) == 12,
            result,
        )
        wp4.refuse_grammar(package, binary, image)
    print("ARCHIVED PACKAGES: PASS")


if __name__ == "__main__":
    main()
