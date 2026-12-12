# Shared secrets: Build

## What you will build

You build API key authentication in three small stages, in plain Python. First a function checks a key, then you rotate keys without downtime, then a small web API uses the check. Every stage has a test you can run. You need no network after installation and no cloud account.

!!! tip "Key idea"

    Store only a verifier per key ID, compare safely, and keep two keys active while you rotate.

## Overview

```mermaid
flowchart LR
    S1[1. Check<br/>a key] --> S2[2. Rotate<br/>keys]
    S2 --> S3[3. HTTP API<br/>with tests]
```

*How do the stages build on each other?* The same check function is used in all three stages.

- **Stage 1:** a function that finds a key by its ID and verifies the secret.
- **Stage 2:** two functions that add a new key and disable an old one.
- **Stage 3:** a Flask endpoint that reads the key from a header.

**Your path through this lesson** (40 minutes)

1. How do I check a key safely? (15 min)
2. How do I rotate a key without downtime? (10 min)
3. How do I protect an HTTP endpoint? (15 min)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** a fictional Order Service. Billing Service holds the key `billing-k1.EXAMPLE_SECRET_1`.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up the lab"
cd docs/security/iam/m2m-auth/shared-secrets/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Step 1: How do I check a key safely?

!!! tip "Key idea"

    The key ID selects the stored record, and a constant-time comparison checks the secret against its verifier.

A key has two parts: `billing-k1` is the key ID, `EXAMPLE_SECRET_1` is the secret. The server stores a verifier of the secret, never the secret itself.

!!! note "Definition: Verifier"

    A verifier is a value derived from a secret that lets the server check the secret without storing it. **Example:** the SHA-256 hash of the secret.

File [keys.py](lab/keys.py), core part:

```python title="Python: check_key in keys.py"
def check_key(presented, needed_scope):
    key_id, _, secret = (presented or "").partition(".")
    record = REGISTRY.get(key_id)
    if record is None or not record["active"]:
        return 401, None
    if not hmac.compare_digest(record["verifier"], verifier(secret)):
        return 401, None
    if needed_scope not in record["scopes"]:
        return 403, record["client"]
    return 200, record["client"]
```

`hmac.compare_digest` takes the same time for every input. An attacker cannot learn from response times how many characters were right.

| Presented | Result |
|---|---|
| `billing-k1.EXAMPLE_SECRET_1`, needs `orders.read` | `(200, 'billing')` |
| same key, needs `orders.delete` | `(403, 'billing')` |
| `billing-k1.wrong` | `(401, None)` |

*Which result belongs to which input?* An unknown or wrong key gives 401; a known key without the right scope gives 403.

??? question "Quick check: Why does the key contain a non-secret ID?"

    The server can find the right record directly and log the ID safely. The secret itself is never logged.

## Step 2: How do I rotate a key without downtime?

!!! tip "Key idea"

    Activate the new key first, let the caller switch, and disable the old key last.

Keys must change regularly and at once after a leak. If you replace a key in one go, the caller fails until it has the new one.

```python title="Python: rotate a key without downtime"
add_key("billing-k2", "EXAMPLE_SECRET_2", "billing", {"orders.read"})
# both keys work now; Billing Service switches to billing-k2
disable_key("billing-k1")
```

```mermaid
sequenceDiagram
    participant Op as Operator
    participant O as Order Service
    participant B as Billing Service
    Op->>O: 1. add billing-k2
    Op->>B: 2. deliver billing-k2
    B->>O: 3. calls with billing-k2
    Op->>O: 4. disable billing-k1
```

*In which order does rotation happen?* New key active, caller switched, old key disabled.

Run `python keys.py`. The last two lines show the new key working and the old key rejected:

```text title="Output of python keys.py"
(200, 'billing')
(401, None)
```

!!! warning "A leaked key has no overlap"

    If a key is known to be stolen, disable it at once. The overlap is only for planned rotation.

??? question "Quick check: Billing Service still uses billing-k1 when you disable it. What does it see?"

    401 on every call, until it switches to billing-k2.

## Step 3: How do I protect an HTTP endpoint?

!!! tip "Key idea"

    The endpoint reads the key from a header, calls the same check and maps the result to an HTTP status.

File [app.py](lab/app.py) uses Flask, a small Python web framework:

```python title="Python: Flask endpoint in app.py"
@app.get("/orders/<int:order_id>")
def read_order(order_id):
    status, client = check_key(request.headers.get("X-API-Key"), "orders.read")
    if status == 401:
        return jsonify(error="unknown or disabled key"), 401
    if status == 403:
        return jsonify(error="missing permission"), 403
    return jsonify(id=order_id, caller=client)
```

File [test_keys.py](lab/test_keys.py) tests the check, the rotation and the endpoint. Run `python -m pytest -q`. Expected: `3 passed`.

| Request | Expected |
|---|---|
| `X-API-Key: billing-k1.EXAMPLE_SECRET_1` | 200, `{"id": 42, "caller": "billing"}` |
| no header | 401 |
| valid key without `orders.read` | 403 |

*What does the endpoint return?* The same three results as the function, now as HTTP status codes.

??? question "Quick check: Why must the key never appear in the URL, for example ?key=...?"

    URLs end up in logs, browser history and proxies. The key would leak. Send it in a header over HTTPS.

## Putting it together

```mermaid
flowchart TD
    R[Request with X-API-Key] --> C[check_key]
    C -->|unknown or wrong| U[401]
    C -->|known, no scope| F[403]
    C -->|known, scope ok| OK[200]
    class R caller
    class U,F fail
    class OK ok
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does the finished service decide?* One check function, three possible answers.

**Clean up:** run `deactivate` to leave the virtual environment. The lab starts no server.

**You can now:**

- store a verifier instead of the key and compare in constant time
- rotate keys with an overlap and retire the old key
- protect a Flask endpoint with an API key header

## Check your understanding

??? question "1. Why does the server store a verifier and not the secret?"

    A leaked key table then contains no usable keys. The server can still check a presented key by computing its verifier.

??? question "2. Predict: billing-k2 was added, billing-k1 is still active. Which keys work?"

    Both. This is the overlap window of the rotation.

??? question "3. Spot the mistake: if stored_verifier == verifier(secret): ..."

    A normal comparison can stop at the first different character and leak timing. Use `hmac.compare_digest`.

??? question "4. A key leaked in a public repository. What do you do first?"

    Disable it at once, then issue a new key. Do not wait for an overlap.

??? question "5. Transfer: how would you add an expiry date to each key?"

    Store an `expires_at` value in the record and return 401 when the current time is later.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Compare: [Access token validation, Build](../../../access-token-validation/levels/04-build/index.md) replaces the key with a signed token.
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md): when API keys are the right choice.

## Sources

Checked 2026-12-12. The lab was executed in the authoring session (3 tests passed with Flask 3.1).

- [Python hmac.compare_digest](https://docs.python.org/3/library/hmac.html#hmac.compare_digest)
- [OWASP REST Security Cheat Sheet: API keys](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Flask testing](https://flask.palletsprojects.com/en/stable/testing/)
