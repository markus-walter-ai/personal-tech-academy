# Solutions

## Exercise

Client authenticates at the token endpoint and obtains a 300-second read token. It sends that token to the API. At 10:06 the token has expired; request a fresh token.

## Quiz

The client assertion proves client identity at the authorization server. The access token represents access at the resource server.

### Delegated access

A Client Credentials token represents the application's own access. It does not automatically identify the original user. A token for Customer Backend alone cannot be forwarded to Billing if the audience does not match. Obtain an authorized target-specific delegated token, or combine a valid Billing user token with independent service authentication. Check the user-specific object permission and any required actor permission.

## Interview

Use private_key_jwt or mTLS where supported; register the public key or certificate identity and validate the client proof according to the protocol.
