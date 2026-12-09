# Orientation-first entry (DID-29–31)

Use this pattern at topic and level entry. The headings are structural markers. The content must be useful without opening another page.

## What it is

Give a plain, vendor-neutral answer. Explain why the topic exists and where a developer meets it.

## Overview

Map a few meaningful families, parts or dimensions. Give each a plain meaning and explain overlap. A narrow topic can show components or a workflow instead of alternative technologies.

State which names are recognition-only. Give a short reading path, time estimate and prerequisites. Separate optional reference time.

## Worked example: {{descriptive title}}

Say whether this is fictional, conceptual or runnable. Introduce each actor, its role, the initial state, and what the example demonstrates. Explain the mechanism before the diagram or configuration.

For implementation, replace the first heading with "What you will build". Explain the result, safe environment and build plan before the labeled lab.

### Regression examples

**Reject:** "The Billing Service must read order 42 from the Order Service." A reader cannot tell what topic is being explained or who those actors are.

**Better:**

Machine-to-machine authentication lets software prove its identity to another system without a human signing in. The receiving system needs to decide who can access it and what they may do.

There are several families: shared secrets, tokens issued by a trusted authority, key or certificate proof, and credentials supplied by a platform. They can overlap. A platform may supply a token.

**Worked example (fictional):** Billing Service is a program that needs to read one order. Order Service is the receiving API. An authorization server issues a read-only token. We will trace how the caller obtains the token and uses it.

This illustrates a teaching order, not a required text or taxonomy for every topic. The full lesson still needs its own worked result, check, source and limitations.

### Acceptance

Read only the opening. Can a new reader explain the topic, need, categories or components and next step? Does the example have a label and introduced actors? Can the core reader skip the catalogue and still meet all required objectives? If not, revise.
