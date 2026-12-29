#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# The three simultaneous views of the real v0 run, in one tmux window. READ ONLY: nothing here writes to OCI, to the Relay or to the IaC repository.
#   views-v0.sh <iac-repo> <compartment-ocid>        (the OCI CLI profile of the owner is POC; the relay container is cic-real-relay)
set -euo pipefail
IAC=${1:?iac repository}; COMP=${2:?compartment ocid}; S=cic-v0-views
tmux kill-session -t "$S" 2>/dev/null || true
# 1. OCI: what the provider holds (list calls only, every 5 s)
tmux new-session -d -s "$S" -n views \
  "watch -n 5 'for k in \"network vcn\" \"network subnet\" \"compute instance\"; do echo \"== \$k\"; oci --profile POC \$k list --compartment-id $COMP --all --query \"data[*].{name:\\\"display-name\\\",state:\\\"lifecycle-state\\\",tags:\\\"freeform-tags\\\"}\" --output table 2>&1 | head -12; done'"
# 2. Git: the state and intent branches of the IaC repository
tmux split-window -h -t "$S" "watch -n 3 'git -C $IAC log --graph --all --oneline --decorate | head -30'"
# 3. Relay: the relay writes its log to /run-demo/relay.log inside the container (docker logs shows it only after the relay stopped)
tmux split-window -v -t "$S" "docker exec cic-real-relay tail -n 20 -F /run-demo/relay.log 2>&1 | cut -c1-200"
tmux select-layout -t "$S" tiled; tmux attach -t "$S"
