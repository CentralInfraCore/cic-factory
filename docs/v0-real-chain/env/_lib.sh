# shellcheck shell=bash
# Shared by the demo's environment scripts. Secrets are created at run time under a private runtime directory and never written elsewhere.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
# shellcheck source=../PINS.env
. "${PINS_FILE:-$HERE/PINS.real.env}"
RT=${CIC_REAL_RT:-${XDG_RUNTIME_DIR:?XDG_RUNTIME_DIR is required}/cic-real}
VAULT_NAME=cic-m1-vault
mkdir -p "$RT" && chmod 700 "$RT"
# relay_log prints the relay's log: from the running container's memory, or from the container log once it has exited (the start script
# prints the file when the relay stops).
relay_log() { docker exec "$1" cat /run-demo/relay.log 2>/dev/null || docker logs "$1" 2>&1 || true; }
