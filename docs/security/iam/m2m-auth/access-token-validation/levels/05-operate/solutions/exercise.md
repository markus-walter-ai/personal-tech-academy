# Exercise solution: runbook for a 401 wave

**Runbook**

1. Scope: are all callers affected or only one? All points to the API or issuer; one points to that caller.
2. Reason: read the logged reason (`invalid_signature`, `token_expired`, `invalid_audience`, `invalid_issuer`).
3. Claim: compare the logged `kid`, `aud`, `iss` and times with the expected values. Never paste full tokens.
4. Change: check what changed just before the first error: key rotation, deployment, configuration, host.

| Case | Cause | Immediate fix | Prevention |
|---|---|---|---|
| (a) all callers, `invalid_signature` after key switch | API cached the old JWKS | reload keys or restart with fresh cache | announce phase before switch; refetch JWKS on unknown `kid` |
| (b) one caller, `token_expired`, one host | clock skew on that host | fix time sync | NTP monitoring; leeway of 30 to 60 s |
| (c) one caller, `invalid_audience` after its deployment | caller requests a token for the wrong API | correct its audience or scope setting | integration test against the real audience |
