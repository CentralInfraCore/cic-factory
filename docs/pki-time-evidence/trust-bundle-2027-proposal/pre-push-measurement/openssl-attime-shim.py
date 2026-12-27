#!/usr/bin/env python3
# TEST SCAFFOLDING: adds -attime to `openssl verify` only; everything else passes through unchanged.
import os, sys
real = "/usr/bin/openssl"
args = sys.argv[1:]
at = os.environ.get("TEST_ATTIME_EPOCH")
if at and args and args[0] == "verify":
    args = [args[0], "-attime", at] + args[1:]
os.execv(real, [real] + args)
