"""Check and rotate API keys of the form <key ID>.<secret>. Plain Python."""
import hashlib
import hmac


def verifier(secret):
    return hashlib.sha256(secret.encode()).hexdigest()


# key ID -> stored record. The secret itself is never stored.
REGISTRY = {
    "billing-k1": {"verifier": verifier("EXAMPLE_SECRET_1"), "client": "billing",
                   "scopes": {"orders.read"}, "active": True},
}


def check_key(presented, needed_scope):
    """Return (status, client) for a request that needs needed_scope."""
    key_id, _, secret = (presented or "").partition(".")
    record = REGISTRY.get(key_id)
    if record is None or not record["active"]:
        return 401, None
    if not hmac.compare_digest(record["verifier"], verifier(secret)):
        return 401, None
    if needed_scope not in record["scopes"]:
        return 403, record["client"]
    return 200, record["client"]


def add_key(key_id, secret, client, scopes):
    REGISTRY[key_id] = {"verifier": verifier(secret), "client": client,
                        "scopes": set(scopes), "active": True}


def disable_key(key_id):
    REGISTRY[key_id]["active"] = False


if __name__ == "__main__":
    print(check_key("billing-k1.EXAMPLE_SECRET_1", "orders.read"))    # (200, 'billing')
    print(check_key("billing-k1.EXAMPLE_SECRET_1", "orders.delete"))  # (403, 'billing')
    print(check_key("billing-k1.wrong", "orders.read"))               # (401, None)
    add_key("billing-k2", "EXAMPLE_SECRET_2", "billing", {"orders.read"})
    print(check_key("billing-k2.EXAMPLE_SECRET_2", "orders.read"))    # (200, 'billing')
    disable_key("billing-k1")
    print(check_key("billing-k1.EXAMPLE_SECRET_1", "orders.read"))    # (401, None)
