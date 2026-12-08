# Solution: Design an enterprise platform

One possible design uses separate production and non-production clusters, with additional dedicated environments for incompatible trust levels. Consider managed control planes and a managed database. Use limited identities, approved delivery and observability. Assume 99.9% availability, a 60-minute RTO and a 15-minute RPO only for this exercise. Test a zone failure, a database restore and a failed release. Assign ownership and compare cost and complexity with a shared cluster.
