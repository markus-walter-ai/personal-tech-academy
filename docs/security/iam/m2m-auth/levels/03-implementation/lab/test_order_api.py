import time
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from order_api import create_app

ISS = "https://issuer.example.invalid"
AUD = "order-service"
private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
client = TestClient(create_app(lambda _: private.public_key(), ISS, AUD))


def issue(changes=None, key=private, typ="at+jwt"):
    now = int(time.time())
    claims = {"iss": ISS, "aud": AUD, "sub": "billing-service", "client_id": "billing-service", "iat": now, "exp": now + 300, "scope": "orders.read", "jti": "lab-42"}
    claims.update(changes or {})
    return jwt.encode(claims, key, algorithm="RS256", headers={"typ": typ})


def call(token):
    return client.get("/orders/42", headers={"Authorization": f"Bearer {token}"})


def test_read():
    response = call(issue())
    assert response.status_code == 200 and response.json() == {"id": 42}


def test_missing():
    assert client.get("/orders/42").status_code == 401


def test_expired():
    assert call(issue({"exp": int(time.time()) - 1})).status_code == 401


def test_wrong_audience():
    assert call(issue({"aud": "inventory-service"})).status_code == 401


def test_wrong_issuer():
    assert call(issue({"iss": "https://other.example.invalid"})).status_code == 401


def test_wrong_signature():
    assert call(issue(key=other)).status_code == 401


def test_wrong_type():
    assert call(issue(typ="JWT")).status_code == 401


def test_missing_scope():
    assert call(issue({"scope": "orders.write"})).status_code == 403
