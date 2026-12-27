# Stamper home page pin change (2026-12-27)

The preflight of the probe stopped on the pin of `https://stamper.itconsult.co.uk/` before any request to the TSA endpoint. The pages `terms.html`, `stamp-tsa.html` and `keys/stamper-ca.pem` still matched their pins.

- old pin: `ee4d654156429351fae32dca47cce9c19a43f1e69bac8c932449c08bca585031` (kept as `policy-snapshots/stamper-home.html`)
- new pin: `8929bf8cf2dcea4782f1ee5c646f981ad18745d84e653bf223a13399c7fd28ee` (`policy-snapshots/stamper-home.2026-12-27-changed.html`)
- changes in the page: the word "free" added twice in the sentence on PGP and RFC 3161 timestamps; a new link "Stamper Key & Timestamp Status" (`/stamper-status.txt`); "Last updated" 01 August 2026 -> 27 December 2026.
- the status page was fetched once (read only) and kept: `policy-snapshots/stamper-status.2026-12-27.txt` (+ `.headers`), sha256 `2d19344eebd0d7cb84cbbd9e89b0499072d91f3aced93e83933660d10ccd1b40`. It lists the RFC 3161 key for IDs 2113996-now as `CN=Stamper Timestamping Key 1` (the pinned TSA certificate has the same subject, valid 2025-12-19..2055-12-12), reports no clock-inaccuracy incident "to date", and states no revocation or restriction. The clear signature (offline Stamper Certification Key) was NOT verified: the key was not imported.
- accepted by the owner on 2026-12-27 on the condition that the status page shows no key change, revocation, accuracy problem or service restriction; none is shown.
- unchanged: the manifest (`3d3ee027...6e0a`), the request (`46c72d4d...f6ebf`), the probe request (`956ba0f7...6c64`), their nonces.
