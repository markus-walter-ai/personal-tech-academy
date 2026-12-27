---
name: review-technical-accuracy
description: review technical accuracy for Personal Tech Academy.
---
# review-technical-accuracy

CONTENT_RULES.md has priority. This skill gives help, not extra obligations.
Read AGENTS.md and LEARNING_DESIGN.md first.
1. Check claims against primary sources and version scope, particularly failure modes and guarantees.
2. Validate example consistency, syntax and commands; mark untested labs and uncertain details.
3. Separate conceptual teaching simplifications from real implementation behavior.

Check definitions, actor/action statements and limits against authoritative sources. Do not trade accuracy for simplicity. Do not claim formal ASD-STE100 compliance.

Check each teaching model against its documented assumptions and numerical examples. Distinguish a simulation from a real system. Validate boundary cases and do not claim a model guarantees production behavior.

For concrete AWS examples, verify service roles and integration behavior from primary sources. Check for false guarantees about availability, idempotency, consistency, delivery, scaling and cost. Distinguish application code from managed service behavior. No claim of deployment without evidence.

Provide source and example evidence to verify-learning-content. Flag unsupported important claims, incorrect outputs, unsafe commands and contradictions as blockers. Distinguish conceptual reasoning from executed tests; never mark an unrun test as passed.
