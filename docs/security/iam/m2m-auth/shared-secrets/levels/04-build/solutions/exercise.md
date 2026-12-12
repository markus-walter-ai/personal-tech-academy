# Exercise solution

1. `python keys.py` prints `(200, 'billing')`, `(403, 'billing')`, `(401, None)`, `(200, 'billing')`, `(401, None)`. `python -m pytest -q` reports 3 passed.
2. A possible change in `check_key`, right after the record lookup:

```python title="Python: expiry check in check_key"
if record.get("expires_at") and time.time() > record["expires_at"]:
    return 401, None
```

3. A possible test:

```python title="Python: test for an expired key"
def test_expired_key():
    keys.REGISTRY["billing-k1"]["expires_at"] = time.time() - 1
    assert keys.check_key(GOOD, "orders.read") == (401, None)
```
