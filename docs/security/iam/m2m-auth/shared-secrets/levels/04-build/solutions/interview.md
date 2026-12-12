# Interview solution

Use keys of the form key ID plus secret. Store per key ID a verifier (a hash for high-entropy secrets), the client, scopes, an active flag and an optional expiry. Compare with a constant-time function. Accept keys only in a header over HTTPS and never log them; log the key ID. Rotate with an overlap: add the new key, let the caller switch, then disable the old key. After a leak, disable the key at once.
