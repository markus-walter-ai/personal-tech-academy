# Exercise solution

**0003: Store orders in PostgreSQL**

Status: accepted. Context: two processes change orders at the same time, and files lose changes. Options: files with locks, or PostgreSQL. Decision: PostgreSQL. Consequences: safe parallel changes, but we must run and back up a database.

The new record starts with "0021: Use a managed PostgreSQL service", "Status: accepted" and "Supersedes: 0003".

In the old record only the status changes: "Status: superseded by 0021".
