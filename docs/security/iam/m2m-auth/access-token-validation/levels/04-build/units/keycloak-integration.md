# Optional lab: connect Keycloak

## What you will build

The local [Level 4 lab](../index.md) uses a test issuer. In this optional extension, a real authorization server issues a token after it authenticates the Billing Service. Keycloak runs only on your own computer.

## Overview

Create a disposable Keycloak instance, register a client, obtain a token and send it to the existing protected FastAPI API. The API checks the public signing key, claims and permission. This path was not executed in the previous authoring session.

**Unit ID:** access-token-validation-l4-keycloak · **Prerequisites:** completed local lab and Docker. **Time:** 30–60 min.

The file paths and shell commands below assume the same lab directory as Level 4.

## Lab example: real client credentials flow

Keycloak is an identity and authorization server. This extension replaces the test issuer with a real client credentials request. The API remains responsible for token validation and permissions.

This path is documented from the official Keycloak administration and container guides. It has not been live-tested. Use only a disposable local instance. Do not expose development mode to other machines. No AWS resources are provisioned.

### Start and configure Keycloak

Use Docker on your own computer. Choose an exact supported Keycloak image tag from the official container registry. Set KEYCLOAK_IMAGE to that image name and tag. Use a new local admin password, not a real account password.

```sh title="Terminal: start Keycloak in Docker with a lab admin password"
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

```python title="Python: live_api.py with keys from the Keycloak JWKS address"
from jwt import PyJWKClient
from order_api import create_app

issuer = "http://localhost:8080/realms/academy"
jwks = PyJWKClient(issuer + "/protocol/openid-connect/certs")
app = create_app(
    lambda token: jwks.get_signing_key_from_jwt(token).key,
    issuer, "order-service", token_profile="keycloak",
)
```

```sh title="Terminal: start the live API"
python -m uvicorn live_api:app --host 127.0.0.1 --port 8000
```

Keycloak typically uses a provider-specific access-token claim typ=Bearer. The explicit lab profile checks that claim after signature validation. If the chosen version or realm uses another token profile, consult its documentation and configure a strict matching validator. Do not disable type or audience checks to make the lab pass. The local HTTP exception is only for loopback development; production requires HTTPS.

### Call the API as Billing Service

Open a third terminal in the lab directory. Activate the virtual environment. Read the generated client secret without printing it:

```sh title="Terminal: read the Billing client secret without echo"
read -r -s -p "Billing client secret: " BILLING_CLIENT_SECRET
echo
export BILLING_CLIENT_SECRET
```

Save the following as a local file billing_client.py. Run python billing_client.py. It requests a token with HTTP Basic client authentication and then uses the returned token in the API request. It does not print the token or secret.

```python title="Python: billing_client.py requests a token and calls the API"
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

Replace Keycloak with a Cognito user pool, and configure a confidential client and custom scope orders/read. Replace or supplement the API's validation boundary with API Gateway JWT authorization. Billing still requests a token and sends a bearer token. Configure the issuer, audience/client ID rule and route scope for Cognito rather than reusing the Keycloak profile. The application still owns object-level access rules. See the [Level 2 AWS mappings](../../02-trace/index.md). No live AWS integration was run.

## 5. Cleanup and next steps

Stop the Uvicorn process with Ctrl+C. Stop the disposable Keycloak container with Ctrl+C in its terminal or docker stop academy-m2m-keycloak. The --rm option removes that container. Unset the lab environment variables in their respective shells. Remove only the temporary live_api.py and billing_client.py files if created. Run deactivate to leave the Python virtual environment. Keep the source files and test results for practice. Never remove unrelated containers or environments.

The lab does not implement refresh-token storage, opaque token introspection, DPoP, certificate issuance, key-rotation policy, rate limiting, retry, caching or production availability. Use established libraries and a supported identity provider for those features. Level 5 will address production incidents and lifecycle concerns.

## Check your understanding

What is different from the test fixture?

??? question "Show the answer"

    Keycloak registers the client and handles the token request. The API still validates the token and permissions. The test fixture only creates test tokens in process.

[Back to Level 4](../index.md).

## Sources

Consulted 2026-12-09: [PyJWT usage](https://pyjwt.readthedocs.io/en/stable/usage.html), [Keycloak containers](https://www.keycloak.org/server/containers), [Keycloak server administration](https://www.keycloak.org/docs/latest/server_admin/), [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725), [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068), [Cognito](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html), [API Gateway JWT](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html).

