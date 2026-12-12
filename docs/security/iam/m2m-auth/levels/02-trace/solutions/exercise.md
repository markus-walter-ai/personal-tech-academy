# Exercise solution: trace one token

1. **Phases:** Billing Service sends `POST /token` with its client ID and secret to the authorization server. It receives a JWT access token. It sends `GET /orders/42` with the token to Order Service, which checks it.
2. **What goes where:** the client secret goes only to the authorization server. The access token goes only to Order Service.
3. **Checks in order:** allowed algorithm and signature (key from the JWKS by `kid`), issuer, audience, expiry, token type, then scope, then the business rule.
4. **Predictions:**

| Case | Result |
|---|---|
| Wrong client secret | 401 `invalid_client` at the token endpoint; no token |
| `aud` is `inventory-service` | 401 at Order Service |
| Request after `exp` | 401 at Order Service |
| `DELETE` with `orders.read` | 403 at Order Service |
| Revoked token, local JWT check | 200 until `exp`, because the API does not ask the issuer |
