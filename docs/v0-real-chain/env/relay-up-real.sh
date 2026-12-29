#!/usr/bin/env bash
# Starts the relay binary in prod trust mode with a REAL OCI connection (the approved Frankfurt endpoint only, TLS verified against the
# system roots), from a release directory written by release-real.sh. The writer identity's signing key stays in the M1 Vault (transit-m1,
# non-exportable); the run token is read from the open store and streamed into the container, never printed. In the read phase the relay
# is started with the external-write effect NOT allowed: a provider write is refused by the relay itself, whatever the intent says.
#   relay-up-real.sh <release-name> [read|write]
# Egress: the relay's own pinned host and blocked address ranges decide (as in the M1/M3 real runs); a docker network cannot narrow it
# further without a host firewall rule, and the relay ignores ambient proxies.
set -euo pipefail
. "$(dirname "$0")/_lib.sh"
REL=$RT/rel/${1:?the release name}; PHASE=${2:-read}
STORE=$HOME/.local/share/cic-m1; CONF=$STORE/plain/config
eval "ENGINE_BIN=$ENGINE_BIN"
NAME=cic-real-relay; NET=cic-real-net
[ "$PHASE" = read ] || [ "$PHASE" = write ] || { echo "phase is read or write" >&2; exit 2; }
if [ "$PHASE" = write ]; then
  # the write phase runs only with the pins the owner's write GO names, and those come from the pins file: a pins file without them (the
  # earlier real-run pins) is refused, so no old GO stays in force
  : "${WRITE_GO_INSTANCE_PARAMS_SHA256:?REFUSED: the pins file names no write GO (WRITE_GO_INSTANCE_PARAMS_SHA256)}" "${WRITE_GO_RELAY_COMMIT:?REFUSED: the pins file names no write GO (WRITE_GO_RELAY_COMMIT)}"
  [ "$(sha256sum "$REAL_INSTANCE_PARAMS" | cut -d' ' -f1)" = "$WRITE_GO_INSTANCE_PARAMS_SHA256" ] || { echo "REFUSED: instance parameters are not the GO's pin" >&2; exit 2; }
  [ "$(git -C "$RELAY_TREE" rev-parse HEAD)" = "$WRITE_GO_RELAY_COMMIT" ] || { echo "REFUSED: relay tree is not the GO's pin" >&2; exit 2; }
  [ -z "$(git -C "$RELAY_TREE" status --porcelain)" ] || { echo "REFUSED: the relay tree has local changes" >&2; exit 2; }
fi
mountpoint -q "$STORE/plain" || { echo "STOP: the store is not open" >&2; exit 1; }
[ -z "$(swapon --noheadings --show=NAME)" ] || { echo "STOP: swap is on" >&2; exit 1; }
[ -f "$REL/relay.env" ] || { echo "no release $REL" >&2; exit 2; }
[ -s "$CONF/vault-writer.env" ] || { echo "STOP: no writer run token file" >&2; exit 1; }
docker network inspect "$NET" >/dev/null 2>&1 || docker network create "$NET" >/dev/null
docker rm -f "$NAME" >/dev/null 2>&1 || true
T="rw,mode=0700,uid=$(id -u),gid=$(id -g)"
docker run -d --name "$NAME" --network "$NET" --add-host host.docker.internal:host-gateway --log-driver json-file --ulimit core=0 --read-only -u "$(id -u):$(id -g)" \
  -e HTTP_PROXY= -e HTTPS_PROXY= -e http_proxy= -e https_proxy= \
  --tmpfs "/run-demo:$T" --tmpfs /etc/cic-relay/components.d:"$T" --tmpfs "/operator:$T" --tmpfs "/pki:$T" --tmpfs "/runtime:$T" --tmpfs "/demo:$T" --tmpfs "/secret:$T" --tmpfs "/tmp:$T" -v "$ENGINE_BIN:/engine:ro" \
  -v "$RT/bin:/bin-demo:ro" -w /run-demo -e HOME=/tmp "$GO_IMAGE" \
  sh -c 'umask 077; mkdir -p state trace audit; while [ ! -f /secret/go ]; do sleep 0.2; done; set -a; . /secret/env; set +a; /bin-demo/relay >/run-demo/relay.log 2>&1; rc=$?; cat /run-demo/relay.log; exit $rc' >/dev/null
push() { tar -C "$1" -cf - . | docker exec -i "$NAME" tar -C "$2" --no-same-owner --no-overwrite-dir -xf -; }
push "$REL/components" /etc/cic-relay/components.d
push "$REL/operator" /operator
push "$REL/pki" /pki
tar -C "$REL/runtime" -cf - approver-keys.json bundle.json log.key | docker exec -i "$NAME" tar -C /runtime --no-same-owner -xf -
mkdir -p "$RT/stage"; rm -rf "$RT/stage/config"; mkdir -p "$RT/stage/config"; cp -r "$REL/config/." "$RT/stage/config/"
tar -C "$RT/stage" -cf - config | docker exec -i "$NAME" tar -C /demo --no-same-owner -xf -
rm -rf "$RT/stage"
docker exec -i "$NAME" sh -c 'cat >/pki/vault-ca.pem' < "$CONF/vault-ca.pem"
APITOKEN=$(openssl rand -hex 24)
{
  grep -vE '^(CIC_REAL_INSTANCE_PARAMS|CIC_OCI_SIGN_MOUNT|CIC_OCI_SIGN_KEY|CIC_ABI_ALLOWED_EFFECTS)=' "$REL/relay.env"
  grep -E '^(VAULT_ADDR|VAULT_TOKEN|CIC_OCI_SIGN_MOUNT|CIC_OCI_SIGN_KEY|CIC_VAULT_MOUNT|CIC_VAULT_KEY)=' "$CONF/vault-writer.env"
  printf 'VAULT_CACERT=/pki/vault-ca.pem\nCIC_ABI_ALLOWED_EFFECTS=%s\n' "$([ "$PHASE" = write ] && echo local,external-read,external-write || echo local,external-read)"
  printf 'CIC_TRACE_V2_DIR=/run-demo/trace\nCIC_AUDIT_REPO_PATH=/run-demo/audit\nCIC_API_TOKEN=%s\nCIC_API_PRINCIPAL_ID=real-1\nCIC_API_PRINCIPAL_TYPE=service\n' "$APITOKEN"
} | docker exec -i "$NAME" sh -c 'cat >/secret/env'
printf 'Authorization: Bearer %s\n' "$APITOKEN" | docker exec -i "$NAME" sh -c 'cat >/secret/auth && touch /secret/go'
umask 077; echo "$APITOKEN" > "$RT/api-token"
for _ in $(seq 1 40); do docker exec "$NAME" sh -c 'test -s /run-demo/relay.log' 2>/dev/null && break; sleep 0.5; done
sleep 3
docker exec "$NAME" sh -c 'grep -E "\"level\":\"(fatal|error)\"|admitted|Module" /run-demo/relay.log | cut -c1-400 | tail -14' || true
