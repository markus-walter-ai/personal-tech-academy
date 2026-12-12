# Exercise: Repair a failing checkout

**Time:** 15 minutes. Paper or Markdown; no installation.

1. Draw the Order Service, database and email provider.
2. Mark the point where a lost response can cause a duplicate order.
3. Propose a design that accepts orders during email outages.
4. Name two costs of your design.

## Success criteria

- Separate order acceptance from optional email delivery.
- Explain how the same logical request can reuse an idempotency key.
- Identify at least two costs or limits.

Hints: A timeout does not prove that the order was not saved. The business permits delayed email.

[Read the solution after your attempt](solutions/exercise-1.md).
