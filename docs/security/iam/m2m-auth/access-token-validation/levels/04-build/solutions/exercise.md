# Exercise solution

1. `python check_jwt.py` prints `(200, 'billing')`, `(403, 'billing')` and `(401, None)` for valid, wrong scope and expired.
2. `python -m pytest -q` reports 11 passed: 3 in `test_check_jwt.py` and 8 in `test_order_api.py`.
3. With `issue({"scope": "orders.write"})`, `test_read` fails: the API returns 403, not 200. The token is valid, but it lacks `orders.read`.
4. A possible new test:

```python title="Python: test for a token with another audience"
def test_other_audience():
    assert check_token(token({"aud": "inventory-service"}), KEY.public_key(), "orders.read")[0] == 401
```

Restore `test_read` and run all tests again.
