# Quiz solution

- **shared-secrets-l4-quiz:** The key ID finds the record directly and is safe to log. The stored verifier means a leaked table contains no usable keys. `hmac.compare_digest` takes the same time for every input, so response times reveal nothing about the secret.
