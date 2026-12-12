"""Stage 2: check a JWT access token. Plain Python with PyJWT, no web framework."""
import jwt

ISSUER = "https://auth.example.com"
AUDIENCE = "order-service"


def check_token(token, public_key, needed_scope):
    """Return (status, caller) for a request that needs needed_scope."""
    try:
        claims = jwt.decode(
            token, public_key, algorithms=["RS256"],  # fixed list, never from the token
            issuer=ISSUER, audience=AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWTError:
        return 401, None
    if needed_scope not in claims.get("scope", "").split():
        return 403, claims["sub"]
    return 200, claims["sub"]


if __name__ == "__main__":
    import time
    from cryptography.hazmat.primitives.asymmetric import rsa

    # Simulate the authorization server: a key pair and one token.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": AUDIENCE, "sub": "billing", "iat": now,
              "exp": now + 300, "scope": "orders.read"}
    token = jwt.encode(claims, private_key, algorithm="RS256")
    expired = jwt.encode({**claims, "exp": now - 10}, private_key, algorithm="RS256")

    public_key = private_key.public_key()
    print(check_token(token, public_key, "orders.read"))     # (200, 'billing')
    print(check_token(token, public_key, "orders.delete"))   # (403, 'billing')
    print(check_token(expired, public_key, "orders.read"))   # (401, None)
