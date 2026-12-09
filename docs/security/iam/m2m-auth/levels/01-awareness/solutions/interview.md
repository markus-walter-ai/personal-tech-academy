# Interview solution

Assign each backend workload an identity. In OAuth client credentials, the caller authenticates to the authorization server and requests a limited access token. The protected API validates the token and checks permissions. Use HTTPS and protect credentials. Depending on the target API, mTLS or a platform-issued identity such as an ECS task role can be an alternative. No human login is required.
