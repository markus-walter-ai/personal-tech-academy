"""Stage 1: check an API key. Plain Python, no web framework."""
import hashlib

# The server stores only a hash of each key, never the key itself.
KEYS = {
    hashlib.sha256(b"EXAMPLE_KEY_BILLING").hexdigest(): {"client": "billing", "scopes": {"orders.read"}},
}


def check_api_key(key, needed_scope):
    """Return (status, client) for a request that needs needed_scope."""
    if not key:
        return 401, None
    entry = KEYS.get(hashlib.sha256(key.encode()).hexdigest())
    if entry is None:
        return 401, None
    if needed_scope not in entry["scopes"]:
        return 403, entry["client"]
    return 200, entry["client"]


if __name__ == "__main__":
    print(check_api_key("EXAMPLE_KEY_BILLING", "orders.read"))    # (200, 'billing')
    print(check_api_key("EXAMPLE_KEY_BILLING", "orders.delete"))  # (403, 'billing')
    print(check_api_key("wrong-key", "orders.read"))              # (401, None)
