import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from check_jwt import AUDIENCE, ISSUER, check_token

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def token(changes=None, key=KEY):
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": AUDIENCE, "sub": "billing", "iat": now,
              "exp": now + 300, "scope": "orders.read"}
    claims.update(changes or {})
    return jwt.encode(claims, key, algorithm="RS256")


def test_token_valid_and_scope():
    assert check_token(token(), KEY.public_key(), "orders.read") == (200, "billing")
    assert check_token(token(), KEY.public_key(), "orders.delete") == (403, "billing")


def test_token_failures():
    pub = KEY.public_key()
    assert check_token(token({"exp": int(time.time()) - 10}), pub, "orders.read")[0] == 401
    assert check_token(token({"aud": "inventory-service"}), pub, "orders.read")[0] == 401
    assert check_token(token({"iss": "https://evil.example"}), pub, "orders.read")[0] == 401
    assert check_token(token(key=OTHER), pub, "orders.read")[0] == 401


def test_rejects_unsigned_token():
    unsigned = jwt.encode({"iss": ISSUER, "aud": AUDIENCE, "sub": "x", "exp": int(time.time()) + 60,
                           "scope": "orders.read"}, None, algorithm="none")
    assert check_token(unsigned, KEY.public_key(), "orders.read")[0] == 401
