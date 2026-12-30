#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# The owner's own OCI steps of the real v0 D1-D6 demonstration (D1 bootstrap, D3 three external changes, D4 deletion) and the independent
# reads (audit of the writer's calls, final state). NOT RUN by the assistant: these are the owner's writes, with the owner's credentials
# (OCI profile POC by default), never the Relay writer's identity.
#   RUN=<absolute run dir of run_d1_d6_real.sh> ./owner-v0.sh d1|d1b|d3a|d3b|d3c|d4|cleanup|state|audit-writes
# Names and sizes are the pinned launch parameters (instance-params-v0-d1d6.json): cic-v0-vcn 10.0.0.0/16, prod-subnet 10.0.1.0/24 private,
# prod-instance VM.Standard.E2.1.Micro AD-1, 50 GB boot, no public IP. --freeform-tags REPLACES the whole map: every command sends the full map.
set -euo pipefail
: "${RUN:?the absolute run directory}"
REAL=${REAL:-$HOME/sync/claude_factory/CIC/v0-2026-12-18/real-chain}
PROFILE=${OCI_PROFILE:-POC}; O() { oci --profile "$PROFILE" "$@"; }
PARAMS=$REAL/instance-params-v0-d1d6.json; TARGET=$REAL/target-vcn-writer.json
[ "$(sha256sum "$PARAMS" | cut -d' ' -f1)" = 951b45c6184ae3780bdff2fa17640679b8c5b1de2003988c9a0aae6e9fede417 ] || { echo "STOP: the launch parameter file is not the pinned one" >&2; exit 2; }
J() { python3 -I -c "import json,sys; d=json.load(open(sys.argv[1])); print(d[sys.argv[2]] if len(sys.argv)<4 else d[sys.argv[2]][sys.argv[3]])" "$@"; }
SCOPE=$(J "$TARGET" scope_id); TENANCY=$(J "$TARGET" tenancy_id); WRITER_USER=$(J "$TARGET" user_id)
AD=$(J "$PARAMS" availability_domain); SHAPE=$(J "$PARAMS" shape); IMAGE=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['source_details']['imageId'])" "$PARAMS")
VCN_NAME=$(J "$PARAMS" vcn_name)
mkdir -p "$RUN/owner"; ENVF=$RUN/owner/ocids.env
# V0_KINDS=vcn,subnet: the scenario on the network objects only: no instance is launched, changed or deleted
TWO=0; case "${V0_KINDS:-vcn,subnet,instance}" in *instance*) ;; *) TWO=1 ;; esac; INS=
load() { [ -s "$ENVF" ] || { echo "STOP: no $ENVF (run d1 first)" >&2; exit 2; }; . "$ENVF"; }
tag() { echo "$(date -u +%FT%TZ) $*" | tee -a "$RUN/owner/owner-steps.log"; }
case "${1:?step}" in
  d1)
    [ ! -e "$ENVF" ] || { echo "STOP: $ENVF exists: D1 was already done in this run" >&2; exit 2; }
    date -u +%FT%TZ > "$RUN/owner/start-time"
    VCN=$(O network vcn create --compartment-id "$SCOPE" --cidr-block 10.0.0.0/16 --display-name "$VCN_NAME" --freeform-tags '{"env":"prod","team":"net"}' --wait-for-state AVAILABLE --query 'data.id' --raw-output)
    SUB=$(O network subnet create --compartment-id "$SCOPE" --vcn-id "$VCN" --cidr-block 10.0.1.0/24 --display-name prod-subnet --prohibit-public-ip-on-vnic true --freeform-tags '{"env":"prod"}' --wait-for-state AVAILABLE --query 'data.id' --raw-output)
    if [ $TWO = 0 ]; then INS=$(O compute instance launch --compartment-id "$SCOPE" --availability-domain "$AD" --shape "$SHAPE" --image-id "$IMAGE" --subnet-id "$SUB" --assign-public-ip false --boot-volume-size-in-gbs 50 --display-name prod-instance --freeform-tags '{"env":"prod"}' --wait-for-state RUNNING --query 'data.id' --raw-output); fi
    umask 077; printf 'VCN=%s\nSUB=%s\nINS=%s\nSCOPE=%s\n' "$VCN" "$SUB" "$INS" "$SCOPE" > "$ENVF"
    tag "D1 done: vcn=${VCN:0:30}… subnet=${SUB:0:30}… instance=${INS:0:30}…" ;;
  d1b)  # D1 was interrupted after the VCN and the subnet were created (the instance launch failed): launch the instance into them and record the OCIDs; no new VCN/subnet
    [ ! -e "$ENVF" ] || { echo "STOP: $ENVF exists: D1 was already completed" >&2; exit 2; }
    VCN=$(O network vcn list --compartment-id "$SCOPE" --display-name "$VCN_NAME" --lifecycle-state AVAILABLE --query 'data[0].id' --raw-output)
    SUB=$(O network subnet list --compartment-id "$SCOPE" --vcn-id "$VCN" --display-name prod-subnet --lifecycle-state AVAILABLE --query 'data[0].id' --raw-output)
    [ -n "$VCN" ] && [ -n "$SUB" ] || { echo "STOP: the VCN or the subnet of D1 is not there" >&2; exit 2; }
    INS=$(O compute instance launch --compartment-id "$SCOPE" --availability-domain "$AD" --shape "$SHAPE" --image-id "$IMAGE" --subnet-id "$SUB" --assign-public-ip false --boot-volume-size-in-gbs 50 --display-name prod-instance --freeform-tags '{"env":"prod"}' --wait-for-state RUNNING --query 'data.id' --raw-output)
    umask 077; printf 'VCN=%s\nSUB=%s\nINS=%s\nSCOPE=%s\n' "$VCN" "$SUB" "$INS" "$SCOPE" > "$ENVF"
    tag "D1 done: vcn=${VCN:0:30}… subnet=${SUB:0:30}… instance=${INS:0:30}… (instance launched by d1b after a capacity failure)" ;;
  d3a) load; O network vcn update --vcn-id "$VCN" --freeform-tags '{"env":"prod","team":"net-a"}' --force --query 'data."freeform-tags"'; tag "D3a: vcn team=net-a" ;;
  d3b) load
    if [ $TWO = 1 ]; then O network subnet update --subnet-id "$SUB" --freeform-tags '{"env":"stage"}' --force --query 'data."freeform-tags"'; tag "D3b: subnet env=stage"
    else O compute instance update --instance-id "$INS" --freeform-tags '{"env":"stage"}' --force --query 'data."freeform-tags"'; tag "D3b: instance env=stage"; fi ;;
  d3c) load; O network vcn update --vcn-id "$VCN" --freeform-tags '{"env":"prod","team":"net-b"}' --force --query 'data."freeform-tags"'; tag "D3c: vcn team=net-b" ;;
  d4)  load
    [ $TWO = 1 ] || O compute instance terminate --instance-id "$INS" --preserve-boot-volume false --force --wait-for-state SUCCEEDED
    O network subnet delete --subnet-id "$SUB" --force --wait-for-state TERMINATED
    O network vcn delete --vcn-id "$VCN" --force --wait-for-state TERMINATED
    tag "D4 done: instance terminated (boot volume not preserved), subnet and vcn deleted" ;;
  cleanup)  # after D6: delete the three objects the Relay created (their OCIDs are in the run's objects-new.json); instance, subnet, VCN in this order
    NEW=$RUN/objects-new.json; [ -s "$NEW" ] || { echo "STOP: no $NEW (D6 did not finish)" >&2; exit 2; }
    id() { python3 -I -c "import json,sys; print([o['resource_id'] for o in json.load(open(sys.argv[1])) if o['kind']==sys.argv[2]][0])" "$NEW" "$1"; }
    [ $TWO = 1 ] || O compute instance terminate --instance-id "$(id instance)" --preserve-boot-volume false --force --wait-for-state SUCCEEDED
    O network subnet delete --subnet-id "$(id subnet)" --force --wait-for-state TERMINATED
    O network vcn delete --vcn-id "$(id vcn)" --force --wait-for-state TERMINATED
    tag "cleanup done: the three objects of D6 deleted" ;;
  state)  # the independent OCI view: what exists in the compartment now (read only)
    echo "-- vcns";      O network vcn list --compartment-id "$SCOPE" --all --query 'data[].{n:"display-name",s:"lifecycle-state",t:"freeform-tags"}' --output table
    echo "-- subnets";   O network subnet list --compartment-id "$SCOPE" --all --query 'data[].{n:"display-name",s:"lifecycle-state",c:"cidr-block",pub:"prohibit-public-ip-on-vnic"}' --output table
    echo "-- instances"; O compute instance list --compartment-id "$SCOPE" --all --query 'data[].{n:"display-name",s:"lifecycle-state",t:"freeform-tags"}' --output table
    echo "-- boot volumes"; O bv boot-volume list --compartment-id "$SCOPE" --availability-domain "$AD" --all --query 'data[].{n:"display-name",s:"lifecycle-state"}' --output table ;;
  audit-writes)  # the independent count of the Relay writer's non-read calls since D1 (the OCI audit log lags by minutes: wait before reading it as final)
    START=$(cat "$RUN/owner/start-time"); END=$(date -u +%FT%TZ)
    O audit event list --compartment-id "$TENANCY" --start-time "$START" --end-time "$END" --all > "$RUN/owner/audit-raw.json"
    python3 -I - "$RUN/owner/audit-raw.json" "$WRITER_USER" <<'PY'
import json, sys
ev = json.load(open(sys.argv[1])).get("data", []); w = sys.argv[2]; n = {}
for e in ev:
    d = e.get("data", {}); i = d.get("identity", {}); r = d.get("request-action") or d.get("request", {}).get("action", "")
    if i.get("principal-id") == w and r.upper() != "GET":
        k = "%s %s" % (r, d.get("event-name", e.get("event-name", "?"))); n[k] = n.get(k, 0) + 1
print("writer calls that are not GET since D1:", sum(n.values())); [print(" ", k, v) for k, v in sorted(n.items())]
PY
    ;;
  *) echo "unknown step" >&2; exit 2 ;;
esac
