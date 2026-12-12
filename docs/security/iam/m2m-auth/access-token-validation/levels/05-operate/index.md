# Access token validation: Operate

## What it is

Token-based authentication rarely fails on the first day. It fails months later: a key rotates, a clock drifts, the authorization server is slow, a secret expires. This level shows the typical failures of the token setup from [Level 4](../04-build/index.md). You learn to prevent them, to recognize them quickly and to fix them.

!!! tip "Key idea"

    Most authentication incidents come from time and change: expiring credentials, rotating keys and drifting clocks.

## Overview

Running M2M Auth means four jobs that repeat:

```mermaid
flowchart LR
    R[Rotate<br/>credentials] --> P[Prevent<br/>failures]
    P --> D[Diagnose<br/>incidents]
    D --> M[Monitor<br/>signals]
    M --> R
```

*Which jobs come with operating M2M Auth?* Rotation, prevention, diagnosis and monitoring, in a loop.

- **Rotate:** replace keys and secrets regularly, without downtime.
- **Prevent:** make the system tolerant to small clock and cache differences.
- **Diagnose:** find the cause of a wave of 401 errors fast.
- **Monitor:** see problems before callers report them.

**Your path through this lesson** (40 minutes, no installation needed)

1. How do you rotate without downtime? (8 min)
2. Why do valid tokens suddenly fail? (8 min)
3. What happens when the authorization server is down? (8 min)
4. How do you diagnose a wave of 401s? (8 min)
5. What do you monitor and log? (8 min)

You need Level 4. **Example used in this lesson:** the same Billing Service, Order Service and authorization server, now in production.

## Step 1: How do you rotate without downtime?

!!! tip "Key idea"

    Make the new credential valid before you use it, and keep the old one valid until nothing uses it anymore.

Every key and secret is replaced from time to time, on a schedule or after a leak. If the old one stops working before every party knows the new one, requests fail.

!!! note "Definition: Key rotation"

    Key rotation replaces a cryptographic key or secret with a new one. **Example:** the authorization server starts signing tokens with `key-2027-01` instead of `key-2026-12`.

The authorization server rotates its signing key in three phases:

| Phase | JWKS contains | Tokens signed with |
|---|---|---|
| 1. Announce | old and new key | old key |
| 2. Switch | old and new key | new key |
| 3. Retire (after the longest token lifetime) | new key | new key |

*Why does phase 2 not break anything?* Every API already knows the new key from phase 1, and old tokens still verify with the old key.

The same overlap works for a client secret: the server accepts two secrets for a while. Billing Service switches. Then the old secret is deleted.

```json title="JWKS document: old and new key during rotation"
{"keys": [{"kid": "key-2026-12", "kty": "RSA", "n": "...", "e": "AQAB"},
          {"kid": "key-2027-01", "kty": "RSA", "n": "...", "e": "AQAB"}]}
```

??? question "Quick check: The longest token lifetime is 5 minutes. When may the old signing key leave the JWKS?"

    At the earliest 5 minutes after the switch, when all tokens signed with it have expired. Add a margin.

## Step 2: Why do valid tokens suddenly fail?

!!! tip "Key idea"

    Small time and cache differences break correct tokens, so allow leeway and refresh keys on demand.

Two causes appear again and again.

!!! note "Definition: Clock skew"

    Clock skew is the time difference between two servers. **Example:** the API clock runs 40 seconds ahead of the authorization server.

With skew, the API can see a fresh token as expired. A **leeway** of a few seconds tolerates this:

```python title="Python: jwt.decode with leeway"
claims = jwt.decode(token, key, algorithms=["RS256"],
                    issuer=ISSUER, audience=AUDIENCE, leeway=30)
```

| Symptom | Cause | Fix |
|---|---|---|
| some tokens fail just after issue or before `exp` | clock skew | time sync (NTP) on all hosts, leeway of 30 to 60 s |
| all new tokens fail after a key rotation | API cached the old JWKS | fetch the JWKS again when the `kid` is unknown |
| all tokens fail after a deployment | `aud` or issuer setting changed | compare the configuration with the token claims |

*Which symptom points to which cause?* Partial failures point to time. Total failures point to keys or configuration.

The PyJWKClient from Level 4 fetches the JWKS once more when a `kid` is unknown. It waits 30 seconds between such fetches, so a flood of fake `kid` values cannot overload the issuer.

??? question "Quick check: Only one of five API instances rejects fresh tokens. What do you check first?"

    The clock of that instance. A single instance with a different result points to local time or a local cache.

## Step 3: What happens when the authorization server is down?

!!! tip "Key idea"

    Caches keep calls running for a while, but when in doubt the API must reject, never allow.

Billing Service should not request a new token for every call. It reuses the token until shortly before it expires:

```python title="Python: token cache in Billing Service"
def get_token():
    if time.time() < cache["expires_at"] - 60:
        return cache["token"]
    answer = request_token()          # POST /token
    cache["token"] = answer["access_token"]
    cache["expires_at"] = time.time() + answer["expires_in"]
    return cache["token"]
```

This saves load. It also bridges short outages of the authorization server.

!!! note "Definition: Fail closed"

    Fail closed means that a system rejects requests when it cannot complete a security check. **Example:** introspection times out, so the API returns 401 or 503 instead of 200.

| Component during issuer outage | Behavior |
|---|---|
| API with local JWT check and cached JWKS | keeps working |
| API with introspection | fails at once, must fail closed |
| Caller with cached token | works until the token expires |
| Caller without token | gets no token; retry with backoff |

*How long does the system survive an outage?* About as long as the cached tokens last, for example 5 minutes.

!!! warning "Never fail open"

    An API that allows requests because the check failed turns an outage into a security hole.

??? question "Quick check: Why should the caller retry with increasing pauses instead of at once?"

    Immediate retries from many callers flood the recovering authorization server and prolong the outage.

## Step 4: How do you diagnose a wave of 401s?

!!! tip "Key idea"

    Narrow it down in a fixed order: which callers, which reason, which claim, which recent change.

A good 401 tells you a lot. The API returns a reason in the `WWW-Authenticate` header and logs it.

```mermaid
flowchart TD
    A[401 wave] --> B{All callers?}
    B -->|yes| C[Check issuer, JWKS,<br/>API config, recent deploy]
    B -->|one caller| D{Reason?}
    D -->|expired| E[Caller clock or token cache]
    D -->|signature| F[Wrong issuer or stale keys]
    D -->|audience| G[Token for another API]
    class A fail
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Where do you look first?* At the scope of the problem: all callers point to the server side, one caller to the caller.

A useful log line names the reason and the token's identity, never the token itself:

```json title="Log line: failed authentication (JSON)"
{"event": "auth_failed", "status": 401, "reason": "invalid_audience",
 "client_id": "billing", "kid": "key-2027-01", "jti": "a81f", "aud": "inventory-service"}
```

This line answers the case at once: Billing Service sent a token meant for the inventory service.

??? question "Quick check: Since 09:02 all callers get 401 with reason invalid_signature. At 09:00 the issuer rotated keys. Likely cause?"

    The API did not load the new key. It cached the old JWKS and does not refetch on an unknown `kid`.

## Step 5: What do you monitor and log?

!!! tip "Key idea"

    Watch error rates by reason, the health of the issuer and the days left before credentials expire.

Good signals show a problem before callers do.

| Signal | Why | Alert example |
|---|---|---|
| 401 and 403 rate per client and reason | first sign of most incidents | 401 rate above 2 % for 5 minutes |
| token endpoint errors and latency | issuer health | error rate above 1 % |
| token requests per client | missing token cache | far more requests than calls ÷ lifetime |
| days until certificate or secret expiry | prevent outages | less than 14 days |
| JWKS fetch failures | stale keys | any failure |

*What should page someone?* Rising auth errors and credentials close to expiry.

!!! warning "Never log tokens or secrets"

    A logged bearer token is a usable credential. Log `client_id`, `kid`, `jti` and the reason instead.

??? question "Quick check: Billing Service makes 1,000 calls per minute and requests 1,000 tokens per minute. What is wrong?"

    It has no token cache. With 5-minute tokens it needs about one token per 4 minutes.

## Putting it together

A fictional incident shows the loop of all four jobs:

```mermaid
sequenceDiagram
    participant A as Authorization server
    participant O as Order Service
    participant M as Monitoring
    A->>A: 09:00 switch to new key
    O->>O: 09:02 old JWKS in cache
    O->>M: 401 invalid_signature rises
    M->>M: 09:03 alert fires
    O->>A: fix: refetch JWKS on unknown kid
```

*What went wrong, and what prevents it next time?* The issuer switched without an announce phase, and the API did not refetch keys. Both rules from Step 1 and Step 2 prevent it.

**You can now:**

- rotate keys and secrets with an overlap window
- explain clock skew and stale JWKS, and set leeway
- describe what keeps working when the issuer is down, and why the API fails closed
- diagnose a 401 wave in a fixed order from good log lines
- choose signals and alerts for M2M Auth

## Check your understanding

??? question "1. Why does key rotation need an announce phase before the switch?"

    APIs must know the new public key before tokens signed with it arrive. Otherwise every new token fails.

??? question "2. Predict: an API clock runs 2 minutes behind, leeway is 30 seconds, tokens live 5 minutes. What happens to tokens near their exp?"

    The API still accepts them up to about 2.5 minutes after expiry. That is 2 minutes of skew plus 30 seconds of leeway. Fix the time sync; leeway only covers small differences.

??? question "3. Spot the mistake: 'If introspection times out, we let the request through so customers are not affected.'"

    That fails open. An attacker could exploit any outage. The API must reject the request.

??? question "4. Only the reporting job gets 401 invalid_audience since this morning. Where do you look?"

    At the reporting job's token request. It probably asks for the wrong audience or scope after a change.

??? question "5. Which three signals would you alert on first, and why?"

    The 401 rate by reason shows failures first. Token endpoint errors show issuer health. Days until credential expiry prevent outages.

??? question "6. Transfer: how would the overlap rule apply to a TLS certificate renewal for mutual TLS?"

    Install and trust the new certificate before the old one expires, switch the clients, then remove the old certificate.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md), now with operations experience, and its [cross-cutting operations unit](../../../levels/03-decide/units/operations-across-mechanisms.md).
- Deep dives: [Shared secrets: rotation](../../../shared-secrets/levels/02-trace/index.md) · [Token validation: key rotation](../02-trace/index.md) · [Mutual TLS: certificate expiry](../../../mutual-tls/levels/02-trace/index.md)

## Sources

Checked 2026-12-12. Standards and library documentation; the incident is fictional. PyJWKClient refresh behavior checked in PyJWT 2.15 source.

- [RFC 7517, JSON Web Key (kid and key sets)](https://www.rfc-editor.org/rfc/rfc7517)
- [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 6750, Bearer error codes](https://www.rfc-editor.org/rfc/rfc6750#section-3.1)
- [RFC 7662, Token introspection](https://www.rfc-editor.org/rfc/rfc7662)
- [RFC 9700, OAuth 2.0 security best current practice](https://www.rfc-editor.org/rfc/rfc9700)
- [PyJWT usage: leeway and PyJWKClient](https://pyjwt.readthedocs.io/en/stable/usage.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
