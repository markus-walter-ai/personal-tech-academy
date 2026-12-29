# JWT Signature Verification and Its RFCs

## What it is

An API that receives a JSON Web Token (JWT) must know that nobody changed or invented it. The signature gives this proof. This page answers one question: **how does the API verify the signature, what does the result prove, and which RFC defines which part?**

[Level 2, Step 2](levels/02-trace/index.md) shows the complete order of checks. This page opens up the first of them.

!!! tip "Key idea"

    A valid signature proves who issued the token and that nobody changed it. It does not prove that the token is still wanted, meant for you, or sufficient for the request.

## Overview

```mermaid
flowchart TD
    S[Authorization server:<br/>signs with private key] --> T[Token]
    S -->|publishes| K[Public key]
    T --> V{API verifies with<br/>public key}
    K --> V
    V -->|matches| C[Continue: iss, aud,<br/>exp, scope]
    V -->|does not match| X[401]
    class C ok
    class X fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Why does the API need no secret?* The private key can sign. The public key can only verify. Everybody may know it.

**Example used on this page:** Alice's token with the scope `orders.read`. An attacker wants to change it to `orders.write`.

## What exactly is signed?

A signed JWT has three parts, separated by dots:

```text title="Structure of a signed JWT"
base64url(header) . base64url(payload) . base64url(signature)
|______________ signed text ____________|
```

!!! note "Definition: base64url"

    Base64url writes bytes with characters that are safe in a URL. It is an encoding, not an encryption. Everybody can decode it.

The signature covers the header **and** the payload in their encoded form. If one character changes, the signature no longer matches.

| Step | Authorization server (sign) | API (verify) |
|---|---|---|
| 1 | encode header and payload | split the token at the two dots |
| 2 | join both with a dot | take the first two parts as they arrived |
| 3 | hash the text and sign the hash with the private key | hash the same text and check the signature with the public key |
| 4 | append the encoded signature | match: continue; no match: 401 |

*Why must the API use the received text and not build it again?* The same JSON can be written with other spaces or another order. Then the bytes and the hash differ.

This description fits RS256: RSA signature with the hash function SHA-256.

## See it run

```python title="Python: sign, verify and change a token"
import base64, json
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=")
def unb64(text):
    return base64.urlsafe_b64decode(text + b"=" * (-len(text) % 4))

private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()

# Authorization server: sign
header = b64(json.dumps({"alg": "RS256", "kid": "key-1", "typ": "at+jwt"}).encode())
payload = b64(json.dumps({"sub": "alice", "scope": "orders.read"}).encode())
signature = private_key.sign(header + b"." + payload, padding.PKCS1v15(), hashes.SHA256())
token = header + b"." + payload + b"." + b64(signature)

# API: verify
def signature_ok(token):
    h, p, s = token.split(b".")
    try:
        public_key.verify(unb64(s), h + b"." + p, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False

forged = b64(json.dumps({"sub": "alice", "scope": "orders.write"}).encode())
print("original:", signature_ok(token))
print("changed scope:", signature_ok(header + b"." + forged + b"." + b64(signature)))
```

```text title="Output"
original: True
changed scope: False
```

We ran this on 2026-12-29 with Python 3.13 and cryptography 50.0.1. PyJWT 2.15.0 also accepted the original token.

*What did the attacker achieve?* He could read and change the payload. He could not create a matching signature without the private key.

!!! warning "Do not use this code in production"

    It shows the mechanism only. Use a maintained library, as in [Level 4](levels/04-build/index.md). A library also checks the algorithm and the claims.

## Which key does the API use?

The header contains `kid`, the ID of the key. The API looks it up in the key set (JWKS) of the issuer that **it** has configured. [Level 2, Steps 2 and 3](levels/02-trace/index.md) explain the key set and key rotation.

Nothing in the header can be trusted before the check. An attacker writes the header too.

| Attack | How it works | Defense |
|---|---|---|
| `alg: none` | the token claims that it needs no signature | accept only algorithms from your own list |
| RS256 changed to HS256 | a weak library uses the public key as a shared secret | fix the algorithm for each key |
| foreign key address (`jku`) | the header points to the attacker's key | take the key address from your configuration |
| token of another issuer | the signature is valid, but the wrong party signed | tie each key to one issuer; check `iss` |
| ID token sent to an API | it is validly signed, but has another purpose | check `typ` and `aud` |

*What do the first three have in common?* The attacker chooses how his own token is checked.

## What does a valid signature not prove?

Alice's account is blocked at 20:00. Her token expires at 20:15. A request arrives at 20:05.

| Token | What the API sees at 20:05 | Result |
|---|---|---|
| JWT, checked locally | signature valid, `exp` not reached | accepted until 20:15 |
| opaque token with fresh introspection | the issuer answers `"active": false` | rejected |

The opaque row assumes that the issuer revokes tokens when it blocks an account.

*Why can the issuer not mark the JWT as expired?* `exp` is part of the signed text, and the token is already with the client. The issuer can only sign a **new** token.

| Way to close the gap | Price |
|---|---|
| short lifetime, for example 5 minutes | more token requests; a small gap remains |
| introspection for risky actions | a call to the issuer for these requests |
| a block list of token IDs (`jti`) or users at the API | the list must reach every API quickly |

**Trade-off:** for reading orders, a gap of 5 minutes is often acceptable. For payments or admin actions, ask the issuer at the moment of the request.

## Which RFC defines what?

| RFC | Defines | Read this first |
|---|---|---|
| [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519) JWT | claims such as `iss`, `sub`, `aud`, `exp` | section 4.1 |
| [RFC 7515](https://www.rfc-editor.org/rfc/rfc7515) JWS | the signature format; how to sign and verify | sections 5.1 and 5.2 |
| [RFC 7518](https://www.rfc-editor.org/rfc/rfc7518) JWA | algorithms such as RS256 and ES256 | sections 3.1 and 3.3 |
| [RFC 7517](https://www.rfc-editor.org/rfc/rfc7517) JWK | public keys as JSON, `kid`, key sets | sections 4 and 5 |
| [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725) best practices | known attacks and defenses | section 3 |
| [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068) access tokens as JWT | required claims, `typ: at+jwt`, checks of the API | section 4 |
| [RFC 7662](https://www.rfc-editor.org/rfc/rfc7662) introspection | how an API asks the issuer | section 2 |

*Where do you start?* For signature verification, read RFC 7515, section 5.2. For everything that an API must check, read RFC 9068, section 4.

!!! note "Definition: JWT and JWS"

    A JSON Web Token (JWT) is the content: a set of claims. A JSON Web Signature (JWS) is the signed envelope around it.

RFC 9068 applies to access tokens. ID tokens are defined by OpenID Connect. Not every provider follows RFC 9068, so read the documentation of your issuer.

## Check your understanding

??? question "1. An attacker decodes a JWT, changes the scope and encodes it again. Where does he fail?"

    At the signature. It belongs to the old text, and he has no private key to sign the new one.

??? question "2. Is it a problem that the API's public key becomes known?"

    No. It is public by design. It can verify signatures, but not create them.

??? question "3. The signature is valid. Which checks are still missing?"

    Issuer, audience, expiry, token type and scope. Then the business rule: does the order belong to this user?

??? question "4. An account is blocked, and the API still accepts the user's JWT for some minutes. Is the signature check broken?"

    No. The signature is correct, and the token has not expired. A local check cannot see the block.

??? question "5. Why does the API keep its own list of allowed algorithms?"

    The header comes from the sender. Without the list, an attacker could choose a weaker check or none.

## Sources

Checked 2026-12-29. The named sections of RFC 7515, RFC 7518, RFC 8725, RFC 9068 and RFC 7662 were read for this page. RFC 7517 and RFC 7519 are listed as references and were not opened again.

- [RFC 7515, JSON Web Signature](https://www.rfc-editor.org/rfc/rfc7515), sections 2, 5.1 and 5.2
- [RFC 8725, JWT best current practices](https://www.rfc-editor.org/rfc/rfc8725), sections 2.1 and 3
- [RFC 9068, JWT profile for OAuth 2.0 access tokens](https://www.rfc-editor.org/rfc/rfc9068), sections 2.2 and 4
- [RFC 7662, OAuth 2.0 token introspection](https://www.rfc-editor.org/rfc/rfc7662), section 2
