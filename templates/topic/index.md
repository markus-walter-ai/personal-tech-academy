<!-- Optional help, not a fixed form. Derive the chapters from the reader question in the topic plan (CONTENT_RULES.md). -->
# {{title}}

Use English and WRITING_STANDARD.md. Insert visible definition boxes with templates/unit/definition.md when new technical terms first matter. Keep all explanations needed for the learning goal on this page.

## What it is
Explain the topic in neutral plain language and why it exists. Give typical real uses; no unexplained fictional example.
## Overview
Map the main families, parts or dimensions and their meaning. Mark technology names for recognition when details are deferred. Distinguish categories and overlaps. Give the first useful reading path.
## How it works
Explain the basic mechanism with a small example and diagram.
## When to use it
Explain alternatives and limits.
## Learn more
Link available levels, prerequisites and related topics.
## Sources
Primary sources, retrieval date and version limits.

Presentation: follow VISUAL_DESIGN.md. Use native cards only for navigation and summaries. Keep the actual explanation visible. Use templates/unit/interactive-example.md for a suitable registered model; always preserve a static example. Do not add arbitrary scripts or external dependencies.

Pre-commit gate (DID-28 / RES-10): review the complete resulting content with verify-learning-content. Check a concrete minimal worked example where the page teaches a concept, learner comprehension, visual explanation, structure, technical accuracy and transfer. Repair blocking findings before committing. Save the final evidence receipt using templates/review/learning-verification.json; never copy placeholder evidence as a pass.

DID-29–31: Use templates/unit/learning-entry.md. The topic overview itself answers what, why and what exists before the reader selects a level. Label the worked example before introducing its actors. Link the optional lookup reference separately.

DID-32: A broad topic may include a navigable map of essential canonical chapters plus recognition and deferred items. Indicate actual available depth. A narrow topic needs only its own core components and relevant alternatives.
