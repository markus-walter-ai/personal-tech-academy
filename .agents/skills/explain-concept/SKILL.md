---
name: explain-concept
description: explain concept for Personal Tech Academy.
---
# explain-concept

CONTENT_RULES.md has priority. This skill gives help, not extra obligations.
Read AGENTS.md and LEARNING_DESIGN.md first.
1. Answer the general question first: what is it, why is it needed, and what are the main approaches or parts? Then label the Order Service example and introduce each actor.
2. Trace cause, action, effect with actual values; compare nearby concepts and state what the abstraction does not guarantee.
3. Use simple English and introduce official technical terms explicitly.

Use a coherent worked example across the entire level page. Explain what happens, who performs it, why and what changes when it fails; no unexplained mandatory cross-links.

Use short English sentences with one main idea. Name the actor and action. Use one term for one concept. Place a definition and concrete example before substantial use.

Use the same data, request and failure in the generic example and AWS mapping. Explain the service role, actual action and remaining application responsibility. Do not equate buying a managed service with applying a design principle.

Follow orient-learner and templates/unit/learning-entry.md. Do not lead with a fictional event. Explain relationships in prose before detailed terminology, diagrams or code. Use recognition-only names sparingly in the overview and teach the essential terms in order.

## Learning Design v3

Teach one idea per step. Start with a one-sentence key idea, then explain in familiar words before the official term. Use the same actors and values in all steps. State a limit once, in the step's warning box; do not add disclaimers to every example. Follow the hard limits and anti-patterns in LEARNING_DESIGN.md sections 3 and 4.


## Minimal examples (DID-43)

Whenever the text names a request, token, certificate, policy, check in code, configuration or command, show a minimal realistic instance with its result (LEARNING_DESIGN.md, "The minimal-example rule"). Prefer generated or executed examples. Give every code block a title that names the artifact and what it shows (LEARNING_DESIGN.md section 6, rule 8).
