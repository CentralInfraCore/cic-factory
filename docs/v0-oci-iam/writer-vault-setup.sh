#!/usr/bin/env bash
# Owner step (NOT run by the assistant): the writer's Vault policy and a short-lived run token, written only into the encrypted store.
#   WRITER_USER_ID=<ocid of cic-poc-writer> M1_OUT=$HOME/.local/share/cic-m1/plain/config ./writer-vault-setup.sh
# Needs the admin token in the environment (VAULT_TOKEN), VAULT_ADDR (https) and the Vault CLI path as used by m3.sh (docker exec V()).
set -euo pipefail
umask 077
: "${WRITER_USER_ID:?}" "${M1_OUT:?}"
HERE=$(cd "$(dirname "$0")" && pwd)
NAME=${M1_VAULT_CONTAINER:-cic-m1-vault}
FP=f5:24:12:26:e3:47:2f:28:eb:50:14:02:06:fd:3d:07
V() { docker exec -i -e VAULT_TOKEN -e VAULT_ADDR=https://127.0.0.1:8200 -e VAULT_CACERT=/vault/config/srv.pem "$NAME" vault "$@"; }
[ "$(findmnt -n -o FSTYPE -T "$M1_OUT")" = fuse.gocryptfs ] || { echo "M1_OUT is not on the gocryptfs store" >&2; exit 1; }
# the key in the Vault must be the one whose fingerprint was uploaded
GOT=$(V read -format=json transit-m1/keys/cic-poc-writer-oci | jq -r '.data.keys | to_entries | max_by(.key|tonumber) | .value.public_key' | openssl pkey -pubin -outform DER | openssl md5 -c | sed 's/^.*= //')
[ "$GOT" = "$FP" ] || { echo "fingerprint mismatch: $GOT" >&2; exit 1; }
V policy write cic-poc-writer - < "$HERE/vault-policy-cic-poc-writer.hcl"
TEN=$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1]))['tenancy_id'])" "$M1_OUT/target.json")
TOKEN=$(V token create -policy=cic-poc-writer -ttl="${M1_TOKEN_TTL:-2h}" -orphan -no-default-policy -field=token)
{
  echo "VAULT_ADDR=${M1_RELAY_VAULT_ADDR:?set M1_RELAY_VAULT_ADDR to the address the Relay container uses}"
  echo "VAULT_TOKEN=$TOKEN"
  echo "CIC_OCI_SIGN_MOUNT=transit-m1"
  echo "CIC_OCI_SIGN_KEY=cic-poc-writer-oci"
  echo "CIC_OCI_SIGN_KEY_ID=$TEN/$WRITER_USER_ID/$FP"
  echo "CIC_VAULT_MOUNT=transit-m1"
  echo "CIC_VAULT_KEY=cic-m1-proof"
} > "$M1_OUT/vault-writer.env"
chmod 600 "$M1_OUT/vault-writer.env"
echo "policy cic-poc-writer written; run token (ttl ${M1_TOKEN_TTL:-2h}) in vault-writer.env, never printed; revoke after the run with the ADMIN token (vault token revoke <writer token>; the writer policy has no default policy, so revoke-self is denied), then check: vault token lookup with the writer token must fail"
