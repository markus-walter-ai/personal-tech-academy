# Quiz solutions

- m2m-auth-l1-token: The authorization server receives the client secret. The protected API receives the access token.
- m2m-auth-l1-denied: Authentication and token validity are not the same as permission. A read-only token lacks delete permission, so the API typically returns 403.
