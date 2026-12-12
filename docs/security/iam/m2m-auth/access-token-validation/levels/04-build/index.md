# Access token validation: Build

## What you will build

You build an API that accepts only valid access tokens, in three small stages. You start with one plain Python function and end with an HTTP API that trusts a real authorization server. Each stage adds one layer and has a test you can run. Stages 1 and 2 need no network after installation and no cloud account.

!!! tip "Key idea"

    Start with one function that verifies a token, then put it behind HTTP, then switch to a real issuer.

## Overview

```mermaid
flowchart LR
    S1[1. JWT check<br/>function] --> S2[2. HTTP API<br/>with tests]
    S2 --> S3[3. Real issuer<br/>optional]
```

*How do the stages build on each other?* Each stage keeps the check of the one before and adds one layer around it.

- **Stage 1:** a function that verifies a signed token and its claims.
- **Stage 2:** the same check inside a web API, with eight automated tests.
- **Stage 3:** the API loads its keys from a real authorization server (Keycloak).

**Your path through this lesson** (50 minutes)

1. How do I check a JWT in code? (15 min)
2. How do I protect an HTTP endpoint? (20 min)
3. How do I connect a real authorization server? (15 min, optional, needs Docker)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** a fictional Order Service. Python code plays both the caller and the authorization server.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up the lab"
cd docs/security/iam/m2m-auth/access-token-validation/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

!!! abstract "Deep dive: API keys"

    Want to start even simpler? [Shared secrets, Build](../../../shared-secrets/levels/04-build/index.md) checks and rotates API keys in plain Python.

## Step 1: How do I check a JWT in code?

!!! tip "Key idea"

    One library call verifies signature, algorithm, issuer, audience and expiry; your code then checks the scope.

Order Service needs only the issuer's public key. File [check_jwt.py](lab/check_jwt.py):

```python title="Python: check_token in check_jwt.py"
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
flowchart TD
    T[Token] --> D[jwt.decode]
    D -->|error| U[401]
    D -->|claims| S{scope ok?}
    S -->|no| F[403]
    S -->|yes| OK[200]
    class U,F fail
    class OK ok
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Where does each result come from?* All identity checks happen inside `jwt.decode`. Only the scope check is your own code.

Run `python check_jwt.py`. It creates a test key pair and tokens, then prints:

```text title="Output of python check_jwt.py"
(200, 'billing')
(403, 'billing')
(401, None)
```

Run `python -m pytest -q test_check_jwt.py`. Expected: `3 passed`.

??? question "Quick check: What happens if you remove issuer=ISSUER from jwt.decode?"

    The API would accept tokens from any issuer whose key matches. Always pin issuer and audience.

## Step 2: How do I protect an HTTP endpoint?

!!! tip "Key idea"

    A web endpoint reads the Authorization header, runs the same check and turns the result into an HTTP status.

File [order_api.py](lab/order_api.py) wraps the check in a FastAPI endpoint, a Python web framework. It also checks the token type `at+jwt` and returns the standard `WWW-Authenticate` header on errors.

```python title="Python: FastAPI endpoint in order_api.py"
@app.get("/orders/{order_id}")
def read_order(order_id: int, authorization: str = Header(default="")):
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(401, "Bearer token required")
    ...  # signature, claims and scope as in stage 1
    return {"id": order_id}
```

File [test_order_api.py](lab/test_order_api.py) sends eight requests through a test client. No port is opened. Run `python -m pytest -q test_order_api.py`. Expected: `8 passed`.

| Test | Changed input | Expected |
|---|---|---|
| valid | nothing | 200 |
| missing, expired, wrong audience, issuer, signature or type | one claim or the key | 401 |
| missing scope | `orders.write` | 403 |

*Which inputs does the API reject?* Every identity problem gives 401; only the missing scope gives 403.

Now break it on purpose. In `test_read`, change `issue()` to `issue({"scope": "orders.write"})`. Run the test: it fails with 403 instead of 200. Undo the change.

??? question "Quick check: Why does the endpoint still need its own check for which orders a caller may read?"

    The token only says `orders.read`. It does not say which orders belong to this caller. That is a business rule.

## Step 3: How do I connect a real authorization server?

!!! tip "Key idea"

    In production the API loads the public keys from the issuer's JWKS address instead of from a local test key.

So far a test helper signed the tokens. A real authorization server, here Keycloak, issues them after it checks the client secret. Only the key source changes in Order Service:

```python title="Python: load public keys from the Keycloak JWKS address"
from jwt import PyJWKClient

issuer = "http://localhost:8080/realms/academy"
jwks = PyJWKClient(issuer + "/protocol/openid-connect/certs")
public_key = jwks.get_signing_key_from_jwt(token).key   # picks the key by kid
```

| | Stages 1 and 2 | Stage 3 |
|---|---|---|
| Who signs tokens | test helper | Keycloak |
| Where the key comes from | the test | the JWKS address |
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
    B->>K: 1. client ID + secret
    K-->>B: 2. access token
    B->>O: 3. GET /orders/42 + token
    Note over O: JWKS key by kid, jwt.decode, scope
    O-->>B: 4. 200, 401 or 403
```

*What does the finished system do?* The same checks as stage 1, now with a real issuer and over HTTP.

**Clean up:** run `deactivate` to leave the virtual environment. Stages 1 and 2 start no server. For stage 3, stop the container with `docker stop academy-m2m-keycloak`.

**You can now:**

- verify a JWT with pinned algorithm, issuer and audience
- turn check results into 200, 401 and 403 in a web API
- switch from a test key to a real issuer's JWKS

## Check your understanding

??? question "1. Predict: a token is signed by a different private key. What does check_token return?"

    `(401, None)`. The signature check inside `jwt.decode` fails.

??? question "2. Spot the mistake: jwt.decode(token, key, algorithms=jwt.get_unverified_header(token)['alg'])"

    The algorithm comes from the token, which the attacker controls. Pin the allowed algorithms in your code.

??? question "3. Your test for a valid token suddenly returns 401 after you changed AUDIENCE to orders-api. Why?"

    The test tokens still carry `aud: order-service`. The audience check now rejects them.

??? question "4. Which single part of Order Service changes when you move from the test helper to Keycloak?"

    Where the public key comes from: the JWKS address of the issuer instead of a local key.

??? question "5. Transfer: how would you test that DELETE is rejected for a read-only token?"

    Issue a token with `scope: orders.read`, send a DELETE request and assert status 403.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Operate](../05-operate/index.md): rotation, failures and monitoring of exactly this setup.
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md): when tokens are the right choice.

## Sources

Checked 2026-12-12. Stage 1 was executed in the authoring session (3 tests passed with PyJWT 2.15 and cryptography 50). Stage 2 tests passed in an earlier session with the pinned versions; stage 3 is documented, not live-tested.

- [PyJWT usage and PyJWKClient](https://pyjwt.readthedocs.io/en/stable/usage.html)
- [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 9068, JWT profile for access tokens](https://www.rfc-editor.org/rfc/rfc9068)
- [RFC 6750, Bearer token usage and WWW-Authenticate](https://www.rfc-editor.org/rfc/rfc6750)
- [Keycloak containers](https://www.keycloak.org/server/containers)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
