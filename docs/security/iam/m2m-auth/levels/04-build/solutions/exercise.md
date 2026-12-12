# Exercise solution

1. `python stage1_api_key.py` prints `(200, 'billing')`, `(403, 'billing')`, `(401, None)`. `python stage2_jwt.py` prints the same three results for valid, wrong scope and expired.
2. `python -m pytest -q` reports 12 passed: 4 in `test_stages.py` and 8 in `test_order_api.py`.
3. With `issue({"scope": "orders.write"})`, `test_read` fails: the API returns 403, not 200. The token is valid, but it lacks `orders.read`.
4. A possible new test:

```python
def test_other_audience():
    assert check_token(token({"aud": "inventory-service"}), KEY.public_key(), "orders.read")[0] == 401
```

Restore `test_read` and run all tests again.
