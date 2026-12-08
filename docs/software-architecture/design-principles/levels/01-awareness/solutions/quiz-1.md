# Quiz answer

Reuse a caller-scoped idempotency key for the same logical request (2 points). Save the order and key in one atomic operation. Protect against concurrent duplicate requests (2 points). Reject a reused key with different request data.
