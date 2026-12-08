# Solution: Investigate HTTP 503 after a rollout

Check the release time, available replicas, readiness conditions, probe events and application logs. Check Service selectors and EndpointSlices. If the new configuration caused the failure, evaluate an approved rollback and database compatibility. Verify HTTP responses and the customer-facing error rate. Add a test that detects the original failure.
