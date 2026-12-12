# Interview solution

1. **Narrow it down:** are all callers affected or one? What reason do the logs show? Which claim is wrong? What changed just before?
2. **Typical causes:** stale JWKS after a signing key rotation (all callers, `invalid_signature`), clock skew (some hosts, `token_expired`), wrong audience after a configuration change, an expired client secret (token endpoint returns `invalid_client`).
3. **Evidence:** structured logs with reason, `client_id`, `kid`, `jti` and claim values, never the token.
4. **Prevention:** rotation with an overlap window, refetch keys on unknown `kid`, time sync with small leeway, token caching in callers, fail closed, alerts on the 401 rate by reason, issuer errors and days until credential expiry.
