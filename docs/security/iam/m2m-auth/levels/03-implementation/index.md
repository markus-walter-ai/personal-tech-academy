# Machine-to-Machine Authentication — Implementation

## What you will build

You will implement the receiver side of machine-to-machine authentication: a Python API that accepts a valid access token and rejects an invalid or unauthorized token.

The main lab runs inside a local test process. It simulates an authorization server by creating signed test tokens. You will not deploy an identity provider, open a network port or use real credentials.

## Overview

| Step | What you will do | Result |
| --- | --- | --- |
| 1 | Run the existing tests | Eight tests pass |
| 2 | Read how the API checks a token | Understand signature, issuer, audience and scope |
| 3 | Change the permission in one test | Observe HTTP 403, then restore the test |
| Optional | Use a real identity provider | Obtain a real OAuth client credentials token |

**Time:** 45–60 min. **Prerequisites:** Python 3.11 or later, basic Python and HTTP, [Level 2](../02-understanding/index.md). No Docker or cloud account for steps 1–3.

## Lab example: a fictional protected Order Service

The application returns order 42 only if the test caller presents a trusted token with read permission. Billing Service is the fictional caller, represented here by a Python test client. Order Service is the protected API. The test issuer represents the token-producing part of an authorization server.

!!! note "Definition: Test issuer"

    A test issuer creates signed tokens inside a test process. It simulates the output of an authorization server. It does not implement OAuth token issuance.

Use Python, FastAPI (a web framework), PyJWT (a JWT library) and cryptography (a cryptographic library). FastAPI TestClient sends HTTP requests to the application in the test process. No port needs to open for this first lab.

```mermaid
flowchart TD
    I[Test issuer fixture] -->|Signed token| B[Billing Service test client]
    I -->|Public key| O[Order Service]
    B -->|GET /orders/42 with bearer token| O
    O -->|200, 401 or 403| B
```

The test fixture creates a temporary RSA private key. The API receives only the corresponding public key. It checks the signature, claims and scope. The fixture and API share a process only for this lab. Do not deploy the fixture as an authorization server.

## How to run the lab

From a local checkout of Personal Tech Academy, change to the lab directory:

```sh
cd docs/security/iam/m2m-auth/levels/03-implementation/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

The virtual environment isolates dependencies from other Python projects. The requirements file pins the direct dependencies used in the test. The tests need no network after installation.

**Expected output:** 8 passed. Previous author test: 8 passed with the versions in requirements.txt. The code and dependencies are unchanged in this reading-path revision; the runtime tests were not repeated.

Files: [order_api.py](lab/order_api.py), [test_order_api.py](lab/test_order_api.py), [requirements.txt](lab/requirements.txt).

## How the protected API works

The factory create_app receives a trusted key resolver, issuer and audience. This lets the test inject a public key. A live deployment can resolve keys from its configured issuer.

```python
claims = jwt.decode(
    token, resolve_key(token), algorithms=["RS256"],
    issuer=issuer, audience=audience,
    options={"require": ["exp", "iss", "aud", "sub", "iat"]},
)
```

RS256 is an RSA signature algorithm using SHA-256. The API fixes the allowed algorithm. It checks expiry, issuer and audience, and requires identity/time claims. The lab accepts the at+jwt header profile by default. It checks the scope after cryptographic validation. A full production RFC 9068 implementation needs all applicable profile requirements, not only this subset.

```python
scope = claims.get("scope", "")
if not isinstance(scope, str) or "orders.read" not in scope.split():
    raise HTTPException(403, "Missing permission")
```

This excerpt omits the response header for brevity. The actual code returns a WWW-Authenticate bearer challenge on errors. It allows only the GET operation. A real Order Service must also check which orders the caller may access.

### Test one valid request and seven failures

| Test | Changed input | Expected |
| --- | --- | --- |
| Valid | Trusted issuer, audience, signature, orders.read | 200, {"id": 42} |
| Missing token | No Authorization header | 401 |
| Expired | exp is in the past | 401 |
| Wrong audience | inventory-service | 401 |
| Wrong issuer | Other issuer | 401 |
| Wrong signature | Signed by unrelated key | 401 |
| Wrong token type | JWT instead of expected at+jwt profile | 401 |
| Missing scope | orders.write | 403 |

Open test_order_api.py. Change the call in test_read from issue() to issue({"scope": "orders.write"}). Run just that test using python -m pytest -q -k test_read. It should fail because the API returns 403 instead of 200. Undo the change and run all tests again. This demonstrates that valid identity and authorization are different checks.

### Bad example: decoding is not verification

Do not implement the following pattern. It is an intentionally incomplete illustration, not runnable authentication code.

```python
# BAD: display/debug decoding is not a security check.
# Do not use decoded, unverified claims for access decisions.
# claims = decode_without_verification(token)
# allow_request(claims)
```

The safe example uses jwt.decode with an explicitly trusted key, allowed algorithm, issuer and audience. It rejects the wrong signature. The API does not use a remote key URL from the token header. Do not log full tokens or private keys.

## Optional next step: use a real authorization server

The local test fixture does not implement OAuth token issuance. A real authorization server registers clients, verifies their credentials and issues access tokens. The caller sends that token to the protected API. Keycloak is one such server.

Read [Keycloak integration](units/keycloak-integration.md) only after the local tests work. It uses Docker and loopback networking. It is documented, but was not live-tested in the previous authoring session. No AWS deployment is needed.

## Limits and cleanup

This lab teaches local JWT checks. It is not a production authentication system: it does not implement credential rotation, token caching, opaque token introspection, DPoP, certificate issuance, rate limiting or production availability. Those are later topics.

Run deactivate to leave the Python virtual environment. Keep the lab source files and test results. The main lab starts no persistent server or container.

## Check your understanding

1. Why does the API need a public key but not the issuer's private key?
2. Why does wrong audience produce 401 while missing scope produces 403 in this lab?
3. What does the test issuer not implement?

??? question "Show the answers"

    1. The public key verifies the issuer's signature. Only the issuer needs the private key to sign.
    2. Wrong audience invalidates the token for this API. Missing scope means the valid token does not grant the operation.
    3. It does not implement client registration, token endpoint authentication or OAuth grant handling. Keycloak provides the separate real-server extension.

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml).

Completion: run the eight tests, deliberately cause and repair a permission failure, explain the difference between the fixture and real issuer.

## Sources

Consulted 2026-12-09: [PyJWT usage](https://pyjwt.readthedocs.io/en/stable/usage.html), [Keycloak containers](https://www.keycloak.org/server/containers), [Keycloak server administration](https://www.keycloak.org/docs/latest/server_admin/), [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725), [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068), [Cognito](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html), [API Gateway JWT](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html).

