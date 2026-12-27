---
name: design-visual-explanation
description: design visual explanation for Personal Tech Academy.
---
# design-visual-explanation

CONTENT_RULES.md has priority. This skill gives help, not extra obligations.
Read AGENTS.md and LEARNING_DESIGN.md first.
1. Show only already introduced components, add one layer at a time.
2. Choose Mermaid or curated SVG using DID-27; label arrows, distinguish control/data paths, explain boundaries and direction in prose.
3. Prefer diagrams supporting a question over decorative complexity; check rendering separately.

Put the diagrams needed for core understanding directly on the level page next to their explanations. Build diagrams progressively; no mandatory click-through.

Use short English labels in diagrams. Introduce terms before they appear in diagrams. Explain arrows with clear actors and actions.

Read VISUAL_DESIGN.md. Use a small interactive model when changing a value or state improves understanding. Prefer the appropriate hybrid diagram format and shared styles. Use registered widgets and the interactive-example template. Keep a static worked example and describe the model limits.

For DID-26, add a small, labeled diagram to the concrete AWS example directly after the generic one. Reuse actors and data. Distinguish application traffic, storage and control actions. Explain arrows and avoid diagrams that imply undocumented AWS guarantees.

Apply DID-27. Choose a format before drawing: Mermaid for simple flows and sequence diagrams; curated SVG for key comparisons, failure boundaries and precise architecture layouts. Use the visual grammar in VISUAL_DESIGN.md and the matching diagram template. Plan positions and routes, label the important arrows, use the same actors across generic/AWS examples. Save local editable SVG source; use meaningful alt text and a caption. Validate static assets and inspect the rendered diagram at narrow, tablet and desktop widths. Record format choice and any unperformed visual check.
