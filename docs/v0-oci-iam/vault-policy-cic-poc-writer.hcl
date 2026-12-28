# Vault policy of the v0 PoC writer run token (M1 Vault, mount transit-m1). Mirrors the policy "cic-m1" of the observer token:
# it may only sign with the writer's OCI request key and with the proof key, and read the public parts. No export, no key management.
path "transit-m1/sign/cic-poc-writer-oci"   { capabilities = ["update"] }
path "transit-m1/keys/cic-poc-writer-oci"   { capabilities = ["read"] }
path "transit-m1/sign/cic-m1-proof"         { capabilities = ["update"] }
path "transit-m1/sign/cic-m1-proof/*"       { capabilities = ["update"] }
path "transit-m1/keys/cic-m1-proof"         { capabilities = ["read"] }
