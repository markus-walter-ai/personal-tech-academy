import pytest

import keys
from app import app

GOOD = "billing-k1.EXAMPLE_SECRET_1"


@pytest.fixture(autouse=True)
def fresh_registry():
    saved = {k: dict(v) for k, v in keys.REGISTRY.items()}
    yield
    keys.REGISTRY.clear()
    keys.REGISTRY.update(saved)


def test_check_results():
    assert keys.check_key(GOOD, "orders.read") == (200, "billing")
    assert keys.check_key(GOOD, "orders.delete") == (403, "billing")
    assert keys.check_key("billing-k1.wrong", "orders.read") == (401, None)
    assert keys.check_key("unknown-k9.x", "orders.read") == (401, None)
    assert keys.check_key(None, "orders.read") == (401, None)


def test_rotation_overlap():
    keys.add_key("billing-k2", "EXAMPLE_SECRET_2", "billing", {"orders.read"})
    assert keys.check_key(GOOD, "orders.read")[0] == 200          # old key still works
    assert keys.check_key("billing-k2.EXAMPLE_SECRET_2", "orders.read")[0] == 200
    keys.disable_key("billing-k1")
    assert keys.check_key(GOOD, "orders.read")[0] == 401          # old key retired


def test_http_endpoint():
    client = app.test_client()
    assert client.get("/orders/42", headers={"X-API-Key": GOOD}).get_json() == {"id": 42, "caller": "billing"}
    assert client.get("/orders/42").status_code == 401
    keys.REGISTRY["billing-k1"]["scopes"] = {"orders.write"}
    assert client.get("/orders/42", headers={"X-API-Key": GOOD}).status_code == 403
