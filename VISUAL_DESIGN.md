# Visual design and interactive learning

> [CONTENT_RULES.md](CONTENT_RULES.md) has priority. This guide is a recommendation. Its safety rules for scripts, tracking and external assets stay fixed.

**Learning Design v3 first:** the diagram toolbox, phone-first limits, role classes (`templates/diagrams/mermaid-classes.md`) and page components in LEARNING_DESIGN.md section 6 take precedence over older wording below. `scripts/check_lesson_limits.py` checks node, participant, message, column and code-line limits.

The Academy uses a static, content-first website. The visual design supports understanding. It does not replace the written explanation.

## Reading experience

- Keep the chapter text immediately visible on every level page.
- Use short paragraphs, clear headings, visible definition boxes and readable tables.
- Use native Zensical card grids for topic and course landing pages.
- Use Mermaid for simple flows and sequence diagrams. Prefer curated SVG for key architecture comparisons and explanatory diagrams with important layout. Explain the arrows in text.
- Use color as a secondary signal. Always provide a text label for status or meaning.
- Support narrow screens and keyboard operation. Keep native navigation and search.
- Keep all assets in the repository. Avoid new external scripts, fonts, trackers or services.

## Hybrid diagram contract (DID-27)

Choose the format by teaching goal:
- Mermaid: simple flows, sequence diagrams, dependencies, and small graphs with clear automatic layout. Use short labels and explicit arrow operations.
- Curated SVG: before/after comparisons, fault boundaries, layered systems, generic/AWS comparisons, and diagrams where placement, alignment, or semantic color matters. Prefer this format for the key explanatory diagrams.
- Interactive model: only for meaningful state or calculation changes, under the existing registered-widget contract.

### Visual grammar

Use rounded rectangles for actors, applications and workers; cylinders for databases. Use thin solid arrows for requests and data, dashed arrows for control/management paths, and explicit labels for failures and success. Do not rely on color alone. Introduce terms before the diagram. Explain direction and result afterwards.

Use this palette on a fixed light diagram surface, also in dark site themes:
| Role | Fill | Stroke |
| --- | --- | --- |
| Application or data | #eaf2ff | #2864b7 |
| Supporting infrastructure | #f1f5f9 | #64748b |
| Worker or processing | #fff3df | #a65a0a |
| External or managed provider | #f4edff | #7544ae |
| Failure | #fff0ee | #b42318 |
| Success | #e9f8ef | #18794e |

Use #172b46 for body text, #52637a for normal arrows, #fbfcfe for canvas, #d4dce6 for its border. Use system sans-serif fonts; do not download fonts. A 480-unit canvas, 15-unit node labels, 13-unit edge labels, 20-unit titles, 9-unit corner radii and 1.7–1.8-unit strokes are recommended starting values. Adjust only to avoid overlap and improve reading. Keep a safe margin around all content. Use explicit viewBox, width and height. Target roughly five to seven primary nodes per view; split complex flows into labeled phases when needed. Stack comparisons vertically for tablet and mobile reading. Keep equivalent actors aligned. Avoid crossings; do not route arrows through unrelated nodes or labels. Review at a 360 CSS-pixel narrow viewport as well as tablet and desktop. Prefer readable labels over dense detail.

### Asset workflow

1. Decide the question, actors, edge meanings and intended format.
2. Use templates/unit/diagram-mermaid.md or templates/unit/diagram-svg.md. For comparisons use templates/unit/diagram-compare-svg.md and templates/diagrams/comparison.svg as a starting point.
3. Save curated, editable SVG source next to the lesson as diagrams/<stable-kebab-case-name>.svg. Use Markdown image syntax with a meaningful alt description and the academy-diagram class, followed by a visible caption and prose. The SVG must have title and desc.
4. Use only static SVG geometry and text. Local marker references are allowed. No scripts, event handlers, foreignObject, embedded images, external links, fonts, network resources or CSS imports. No inline HTML SVG in the chapter; reference the local asset.
5. Apply shared academy.css. Preserve a light SVG canvas in dark mode. Keep SVG width responsive and aspect ratio intact; never stretch.
6. Run python scripts/check_diagrams.py and after the Zensical build python scripts/check_diagrams.py --site site. Record a rendered visual review with viewport and issues. Structural validation checks safety, metadata, local references and built assets, not artistic quality.
7. Record the chosen format and why in the review. Migrate legacy Mermaid incrementally, not by blind conversion.

## Interactive teaching

Use an interactive example when a variable, state change or calculation is easier to understand by experimenting. Explain the real mechanism first. Then give the reader a small model with labeled inputs and observable results.

The first approved models are:
- reconciliation: desired count, current count, simulated loss and replacement;
- scheduler: CPU and memory requests compared with available Node resources;
- hpa: simplified desired replica calculation.

These models do not execute Kubernetes operations. State their limits. Do not treat model results as measurements of a real cluster. Keep a complete static explanation available if JavaScript fails or is disabled. Never send input to a server or store personal learning records in the site or the repository. The only exception is the self-check marks of the study aids, which stay in the reader's own browser (localStorage) and can be reset there.

Use templates/unit/interactive-example.md and the shared academy.css and academy.js assets. Reuse an existing model only when its semantics fit the concept. New model types require a reviewed implementation and tests. Authors must not embed arbitrary executable JavaScript in a chapter.

## Review and validation

Check the rendered website on a desktop and a tablet-size viewport. Check card links, contrast, keyboard focus, touch targets, diagram labels, mobile overflow and fallback text. Exercise the widget controls and compare the results with the explanation.

Automated checks test model calculations and the presence of assets and model markup in the built HTML. They do not prove browser rendering, accessibility or learning quality. Report unperformed checks.

## References

[Zensical customization](https://zensical.org/docs/customization/), [card grids](https://zensical.org/docs/authoring/grids/), [admonitions](https://zensical.org/docs/authoring/admonitions/), accessed 2026-12-08. Existing pinned renderer remains unchanged.

For DID-28, the final verifier checks whether each important diagram teaches a specific idea, whether a minimal example remains understandable without the visual, and whether the rendered labels, arrows and layout are clear. Record actual viewports or state that rendering was unavailable. Missing essential visuals or known misleading diagrams block commit until repaired. Decorative figures are not a substitute for a worked example.

## Orientation and reference navigation (DID-29–30)

Use a small concept map or a short comparison when it answers the learner's first question about the whole topic. Introduce the main categories in plain text before a diagram. Do not use generated navigation or a decorative chart as the overview. Label optional provider examples and reference pages clearly; no mandatory click-through for core objectives. Keep the essential reading path short and show separate reading-time estimates for extensions. Prefer a compact table for a handful of comparable categories, not a dense table of every protocol at the start.

## Problem and solution comparisons (DID-33–34)

Use the same actors, operation and labels before and after a design change. Make success and failure explicit in text, not color alone. A simple sequence or flow is suitable for a conceptual mechanism; use curated SVG where exact aligned comparisons are essential. Do not add a diagram for every recognition-only row. Explain what changes and why the remaining limitation motivates the next design.
