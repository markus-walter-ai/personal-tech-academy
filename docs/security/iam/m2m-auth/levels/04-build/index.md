# Machine-to-Machine Authentication: Build

## What you will build

You build the receiver side of machine-to-machine authentication in four small stages. You start with 15 lines of plain Python and end with an HTTP API that checks real tokens. Each stage adds one idea and has a test you can run. You do not need a cloud account, and stages 1 to 3 need no network after installation.

!!! tip "Key idea"

    Start with the smallest working check, then add one layer at a time.

## Overview

```mermaid
flowchart LR
    S1[1. API key<br/>check] --> S2[2. JWT<br/>check]
    S2 --> S3[3. HTTP API<br/>with tests]
    S3 --> S4[4. Real issuer<br/>optional]
```

*How do the stages build on each other?* Each stage keeps the idea of the one before and adds one layer.

- **Stage 1:** a function that recognizes a caller by its API key.
- **Stage 2:** a function that verifies a signed token instead.
- **Stage 3:** the same check inside a web API, with eight automated tests.
- **Stage 4:** the API trusts a real authorization server (Keycloak).

**Your path through this lesson** (60 minutes)

1. How do I check an API key? (10 min)
2. How do I check a JWT in code? (15 min)
3. How do I protect an HTTP endpoint? (20 min)
4. How do I connect a real authorization server? (15 min, optional, needs Docker)

You need Level 2, Python 3.11 or later and basic Python. **Lab used in this lesson:** a fictional Order Service. Python code plays both the caller and the authorization server.

Set up once, from a local copy of this repository:

```sh
cd docs/security/iam/m2m-auth/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Step 1: How do I check an API key?

!!! tip "Key idea"

    The server stores a hash of each key and looks up the caller and its rights by that hash.

The first check needs no library. Order Service keeps a table of known keys and their scopes.

!!! note "Definition: Hash"

    A hash is a fixed-length fingerprint of data. You cannot get the data back from it. **Example:** SHA-256 turns any key into 64 hex characters.

File [stage1_api_key.py](lab/stage1_api_key.py), shortened. Here `sha256(x)` stands for `hashlib.sha256(x.encode()).hexdigest()`.

```python
KEYS = {sha256("EXAMPLE_KEY_BILLING"): {"client": "billing", "scopes": {"orders.read"}}}

def check_api_key(key, needed_scope):
    entry = KEYS.get(sha256(key))
    if entry is None:
        return 401, None
    if needed_scope not in entry["scopes"]:
        return 403, entry["client"]
    return 200, entry["client"]
```

Run `python stage1_api_key.py`:

| Input | Output |
|---|---|
| correct key, `orders.read` | `(200, 'billing')` |
| correct key, `orders.delete` | `(403, 'billing')` |
| wrong key | `(401, None)` |

*Which result belongs to which input?* An unknown key gives 401. A known key without the right scope gives 403.

!!! warning "Never store plain keys"

    If the key table leaks, hashed keys are useless to an attacker. Plain keys would work at once.

??? question "Quick check: Why does a wrong key return 401 and not 403?"

    Order Service does not know who is calling. 403 is only for known callers without permission.

## Step 2: How do I check a JWT in code?

!!! tip "Key idea"

    One library call verifies signature, algorithm, issuer, audience and expiry; your code then checks the scope.

Now the caller sends a token instead of a key. Order Service needs only the issuer's public key. File [stage2_jwt.py](lab/stage2_jwt.py):

```python
def check_token(token, public_key, needed_scope):
    try:
        claims = jwt.decode(
            token, public_key, algorithms=["RS256"],
            issuer=ISSUER, audience=AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWTError:
        return 401, None
    if needed_scope not in claims.get("scope", "").split():
        return 403, claims["sub"]
    return 200, claims["sub"]
```

`jwt.decode` comes from the PyJWT library. It raises an error if any check fails. The list `algorithms=["RS256"]` is fixed in your code, so a forged token cannot choose a weaker algorithm.

```mermaid
flowchart LR
    T[Token] --> D[jwt.decode]
    D -->|error| U[401]
    D -->|claims| S{scope ok?}
    S -->|no| F[403]
    S -->|yes| OK[200]
```

*Where does each result come from?* All identity checks happen inside `jwt.decode`. Only the scope check is your own code.

Run `python stage2_jwt.py`. It creates a test key pair and tokens, then prints `(200, 'billing')`, `(403, 'billing')` and `(401, None)` for an expired token. Run `python -m pytest -q test_stages.py` for the tests of stages 1 and 2. Expected: `4 passed`.

??? question "Quick check: What happens if you remove issuer=ISSUER from jwt.decode?"

    The API would accept tokens from any issuer whose key matches. Always pin issuer and audience.

## Step 3: How do I protect an HTTP endpoint?

!!! tip "Key idea"

    A web endpoint reads the Authorization header, runs the same check and turns the result into an HTTP status.

File [order_api.py](lab/order_api.py) wraps the stage 2 check in a FastAPI endpoint, a Python web framework. It also checks the token type `at+jwt` and returns the standard `WWW-Authenticate` header on errors.

```python
@app.get("/orders/{order_id}")
def read_order(order_id: int, authorization: str = Header(default="")):
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(401, "Bearer token required")
    ...  # signature, claims and scope as in stage 2
    return {"id": order_id}
```

File [test_order_api.py](lab/test_order_api.py) sends eight requests through a test client. No port is opened. Run `python -m pytest -q test_order_api.py`. Expected: `8 passed`.

| Test | Changed input | Expected |
|---|---|---|
| valid | nothing | 200 |
| missing, expired, wrong audience, wrong issuer, wrong signature, wrong type | one claim or the key | 401 |
| missing scope | `orders.write` | 403 |

*Which inputs does the API reject?* Every identity problem gives 401; only the missing scope gives 403.

Now break it on purpose. In `test_read`, change `issue()` to `issue({"scope": "orders.write"})`. Run the test: it fails with 403 instead of 200. Undo the change.

??? question "Quick check: Why does the endpoint still need its own check for which orders a caller may read?"

    The token only says `orders.read`. It does not say which orders belong to this caller. That is a business rule.

## Step 4: How do I connect a real authorization server?

!!! tip "Key idea"

    In production the API loads the public keys from the issuer's JWKS address instead of from a local test key.

So far a test helper signed the tokens. A real authorization server, here Keycloak, issues them after it checks the client secret. Only the key source changes in Order Service:

```python
from jwt import PyJWKClient

issuer = "http://localhost:8080/realms/academy"
jwks = PyJWKClient(issuer + "/protocol/openid-connect/certs")
public_key = jwks.get_signing_key_from_jwt(token).key   # picks the key by kid
```

| | Stages 1 to 3 | Stage 4 |
|---|---|---|
| Who signs tokens | test helper | Keycloak |
| Where the API gets the key | from the test | from the JWKS address |
| Network and Docker | no | yes, local only |

*What changes with a real issuer?* Only where tokens and keys come from. The checks stay the same.

The full guide is the unit [Keycloak integration](units/keycloak-integration.md): start the container, register `billing-service`, request a token and call the API.

!!! warning "Local HTTP only"

    The plain `http://localhost` address is only for this local lab. Production issuers must use HTTPS.

??? question "Quick check: Does Order Service need the Keycloak client secret?"

    No. Only Billing Service uses the secret, to get a token. Order Service needs only the public keys.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant K as Keycloak
    participant O as Order Service
    B->>K: client ID + secret
    K-->>B: access token
    B->>O: GET /orders/42 + token
    Note over O: JWKS key by kid, jwt.decode, scope
    O-->>B: 200, 401 or 403
```

*What does the finished system do?* The same checks as stage 2, now with a real issuer and over HTTP.

**Clean up:** run `deactivate` to leave the virtual environment. Stages 1 to 3 start no server. For stage 4, stop the container with `docker stop academy-m2m-keycloak`.

**You can now:**

- check an API key without storing the plain key
- verify a JWT with pinned algorithm, issuer and audience
- turn check results into 200, 401 and 403 in a web API
- switch from a test key to a real issuer's JWKS

## Check your understanding

??? question "1. Why does stage 1 store a hash of each key instead of the key?"

    A leaked key table then gives an attacker nothing usable. The server can still compare by hashing the incoming key.

??? question "2. Predict: a token is signed by a different private key. What does check_token return?"

    `(401, None)`. The signature check inside `jwt.decode` fails.

??? question "3. Spot the mistake: jwt.decode(token, key, algorithms=jwt.get_unverified_header(token)['alg'])"

    The algorithm comes from the token, which the attacker controls. Pin the allowed algorithms in your code.

??? question "4. Your test for a valid token suddenly returns 401 after you changed AUDIENCE to orders-api. Why?"

    The test tokens still carry `aud: order-service`. The audience check now rejects them.

??? question "5. Which single part of Order Service changes when you move from the test helper to Keycloak?"

    Where the public key comes from: the JWKS address of the issuer instead of a local key.

??? question "6. Transfer: how would you test that DELETE is rejected for a read-only token?"

    Issue a token with `scope: orders.read`, send a DELETE request and assert status 403.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Operate](../05-operate/index.md): rotation, failures and monitoring of exactly this setup.
- Deep dives: [Token validation](../../access-token-validation/index.md) · [OAuth 2.0](../../../authorization/oauth2/index.md)

## Sources

Checked 2026-12-12. Stages 1 and 2 were executed in the authoring session (4 tests passed with PyJWT 2.15 and cryptography 50). Stage 3 tests passed in an earlier session with the pinned versions; stage 4 is documented, not live-tested.

- [PyJWT usage and PyJWKClient](https://pyjwt.readthedocs.io/en/stable/usage.html)
- [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 9068, JWT profile for access tokens](https://www.rfc-editor.org/rfc/rfc9068)
- [RFC 6750, Bearer token usage and WWW-Authenticate](https://www.rfc-editor.org/rfc/rfc6750)
- [Keycloak containers](https://www.keycloak.org/server/containers)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
