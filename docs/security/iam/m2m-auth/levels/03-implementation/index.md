# Machine-to-Machine Authentication — Implementation

Implement a protected Order Service endpoint. A valid access token allows GET /orders/42. An invalid token or missing permission results in 401 or 403. Run the first lab entirely on your computer without Docker, cloud services or real credentials.

**Time:** 45–60 min for the local lab. Optional real identity provider integration is separate. **Prerequisites:** Python 3.11 or later, basic Python and HTTP, [Level 2](../02-understanding/index.md).

**Goals:** implement JWT validation with a library, apply scopes, run negative tests, then understand how to connect an OAuth authorization server.

## 1. The smallest working system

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

## 2. Run the lab

From a local checkout of Personal Tech Academy, change to the lab directory:

```sh
cd docs/security/iam/m2m-auth/levels/03-implementation/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

The virtual environment isolates dependencies from other Python projects. The requirements file pins the direct dependencies used in the test. The tests need no network after installation.

**Expected output:** 8 passed. Actual author test: 8 passed with the versions in requirements.txt; no Docker or live identity provider was tested.

Files: [order_api.py](lab/order_api.py), [test_order_api.py](lab/test_order_api.py), [requirements.txt](lab/requirements.txt).

## 3. How the protected API works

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

## 4. Optional: use a real authorization server (Keycloak)

Keycloak is an identity and authorization server. This extension replaces the test issuer with a real client credentials request. The API remains responsible for token validation and permissions.

This path is documented from the official Keycloak administration and container guides. It was not executed in this session. Use only a disposable local instance. Do not expose development mode to other machines. No AWS resources are provisioned.

### Start and configure Keycloak

Use Docker on your own computer. Choose an exact supported Keycloak image tag from the official container registry. Set KEYCLOAK_IMAGE to that image name and tag. Use a new local admin password, not a real account password.

```sh
read -r -s -p "Lab admin password: " KC_BOOTSTRAP_ADMIN_PASSWORD
echo
export KC_BOOTSTRAP_ADMIN_PASSWORD
docker run --rm --name academy-m2m-keycloak \
  -p 127.0.0.1:8080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD \
  "$KEYCLOAK_IMAGE" start-dev
```

Use the admin console at http://localhost:8080 in a browser. Create realm academy. Create an OpenID Connect client billing-service. Enable client authentication and service accounts roles; disable human login flows for this client. Copy its generated client secret only into your local environment.

Create client scope orders.read and assign it to billing-service as an optional scope. Enable inclusion in the token scope claim. Add an Audience protocol mapper in that scope: included custom audience order-service, add to access token, not ID token. Keep the scope assigned only to clients that should read orders. Do not grant administrative roles. Use the default RSA signing configuration. Set a short access-token lifetime in the realm settings.

### Connect the API to trusted keys

From the same lab directory, in a second terminal, activate the virtual environment and create a local file live_api.py:

```python
from jwt import PyJWKClient
from order_api import create_app

issuer = "http://localhost:8080/realms/academy"
jwks = PyJWKClient(issuer + "/protocol/openid-connect/certs")
app = create_app(
    lambda token: jwks.get_signing_key_from_jwt(token).key,
    issuer, "order-service", token_profile="keycloak",
)
```

```sh
python -m uvicorn live_api:app --host 127.0.0.1 --port 8000
```

Keycloak typically uses a provider-specific access-token claim typ=Bearer. The explicit lab profile checks that claim after signature validation. If the chosen version or realm uses another token profile, consult its documentation and configure a strict matching validator. Do not disable type or audience checks to make the lab pass. The local HTTP exception is only for loopback development; production requires HTTPS.

### Call the API as Billing Service

Open a third terminal in the lab directory. Activate the virtual environment. Read the generated client secret without printing it:

```sh
read -r -s -p "Billing client secret: " BILLING_CLIENT_SECRET
echo
export BILLING_CLIENT_SECRET
```

Save the following as a local file billing_client.py. Run python billing_client.py. It requests a token with HTTP Basic client authentication and then uses the returned token in the API request. It does not print the token or secret.

```python
import os
import httpx

issuer = "http://localhost:8080/realms/academy"
with httpx.Client(timeout=5) as client:
    response = client.post(
        issuer + "/protocol/openid-connect/token",
        auth=("billing-service", os.environ["BILLING_CLIENT_SECRET"]),
        data={"grant_type": "client_credentials", "scope": "orders.read"},
    )
    response.raise_for_status()
    token = response.json()["access_token"]
    result = client.get(
        "http://127.0.0.1:8000/orders/42",
        headers={"Authorization": f"Bearer {token}"},
    )
    print(result.status_code, result.text)
```

Expected output: 200 and {"id":42}. If the token request fails, check client authentication, service account and scope assignment. If GET fails with 401, check exact issuer, audience mapper, signing key, token profile and expiry. A 403 indicates that permission was not granted by the API rule. Do not print a full live token when debugging. Inspect sanitized metadata locally.

```mermaid
sequenceDiagram
    participant B as Python Billing client
    participant K as Keycloak
    participant O as FastAPI Order Service
    B->>K: Client credentials and orders.read
    K-->>B: Signed access token
    B->>O: GET /orders/42 + bearer token
    O->>K: Retrieve public signing keys
    K-->>O: Public keys
    O->>O: Verify signature, claims and scope
    O-->>B: 200, order 42
```

### AWS mapping (conceptual)

Replace Keycloak with a Cognito user pool, and configure a confidential client and custom scope orders/read. Replace or supplement the API's validation boundary with API Gateway JWT authorization. Billing still requests a token and sends a bearer token. Configure the issuer, audience/client ID rule and route scope for Cognito rather than reusing the Keycloak profile. The application still owns object-level access rules. See the [Level 2 AWS mappings](../02-understanding/index.md). No live AWS integration was run.

## 5. Cleanup and next steps

Stop the Uvicorn process with Ctrl+C. Stop the disposable Keycloak container with Ctrl+C in its terminal or docker stop academy-m2m-keycloak. The --rm option removes that container. Unset the lab environment variables in their respective shells. Remove only the temporary live_api.py and billing_client.py files if created. Run deactivate to leave the Python virtual environment. Keep the source files and test results for practice. Never remove unrelated containers or environments.

The lab does not implement refresh-token storage, opaque token introspection, DPoP, certificate issuance, key-rotation policy, rate limiting, retry, caching or production availability. Use established libraries and a supported identity provider for those features. Level 4 will address production incidents and lifecycle concerns.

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
