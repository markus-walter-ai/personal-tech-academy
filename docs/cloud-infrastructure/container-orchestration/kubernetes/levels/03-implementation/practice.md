# Exercises

## Deploy and scale an HTTP application

**Time:** 45 minutes

**Goal:** Deploy a Service and verify its operation.

**Setup:** Dedicated learning cluster; see ../../lab/README.md

1. Read the manifest and predict the result.
2. Run the lab or perform the manual steps in Level 3.
3. Verify the HTTP response, replica count and Pod replacement.

**Success criteria**

- HTTP check succeeds with the expected content.
- Observe two ready replicas, then three, then a replacement Pod.

**Hint:** Check the Service selector and Pod labels separately.

[Read the solution after your attempt](solutions/exercise-1.md).

## Recover from a failed rollout

**Time:** 30 minutes

**Goal:** Recognize a failed image update and restore a working version.

**Setup:** Disposable cluster or paper simulation

1. Explain maxSurge and maxUnavailable.
2. In the lab, change the image to an intentionally invalid tag and inspect rollout status and events.
3. Undo the rollout and verify readiness and HTTP response.

**Success criteria**

- No production change.
- Identify the failure from events and rollout status.
- Restore and verify the working version.

**Hint:** Rollback does not reverse database changes.

[Read the solution after your attempt](solutions/exercise-2.md).
