# Quiz solutions

- **m2m-auth-l2-quiz:** Yes. Bearer describes how the token is presented: possession is enough. Opaque describes the format: the API cannot read it and uses introspection.
- **m2m-auth-l2-order:** First the allowed algorithm and the signature with the issuer's public key. Then issuer, audience, expiry and token type. Scope comes last, because claims are only trustworthy after the signature is verified.
