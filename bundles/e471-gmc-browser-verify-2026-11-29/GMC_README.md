# GMC — verify the certificate in your own browser

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

`verify-gma.html` fetches the signed certificate, its scope and the seal snapshot, verifies the
Ed25519 signature with the visitor's WebCrypto, recomputes the scope root from the rows, and checks
every row against the seal snapshot. **15/15** checks on the clean certificate; a changed row or scope
root fails 3 checks. The same module runs under Node 22 in this bundle (`browser_test.mjs`).

No CAIN code runs in the browser. Record-level: it proves the certificate is signed by the pinned key
and internally consistent, not that the studies are true.
