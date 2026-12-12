# Exercise solution

class TransientError(Exception):
    def __init__(self, message='', retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after

In with_retries: except TransientError as e: ... wait = e.retry_after if e.retry_after is not None else base * 2 ** attempt * (0.5 + rng()); sleep(wait).

Test: raise TransientError('429', retry_after=3) on the first call and TransientError('529') on the second, return 'ok' on the third; assert waits == [3, 1.0]. Result when this solution was run on 2026-12-12: 7 passed.
