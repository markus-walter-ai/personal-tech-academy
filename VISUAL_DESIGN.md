# Visual design and interactive learning

The Academy uses a static, content-first website. The visual design supports understanding. It does not replace the written explanation.

## Reading experience

- Keep the chapter text immediately visible on every level page.
- Use short paragraphs, clear headings, visible definition boxes and readable tables.
- Use native Zensical card grids for topic and course landing pages.
- Use Mermaid for architecture, control flows and sequence diagrams. Explain the arrows in text.
- Use color as a secondary signal. Always provide a text label for status or meaning.
- Support narrow screens and keyboard operation. Keep native navigation and search.
- Keep all assets in the repository. Avoid new external scripts, fonts, trackers or services.

## Interactive teaching

Use an interactive example when a variable, state change or calculation is easier to understand by experimenting. Explain the real mechanism first. Then give the reader a small model with labeled inputs and observable results.

The first approved models are:
- reconciliation: desired count, current count, simulated loss and replacement;
- scheduler: CPU and memory requests compared with available Node resources;
- hpa: simplified desired replica calculation.

These models do not execute Kubernetes operations. State their limits. Do not treat model results as measurements of a real cluster. Keep a complete static explanation available if JavaScript fails or is disabled. Never send input to a server or store personal learning records in the site.

Use templates/unit/interactive-example.md and the shared academy.css and academy.js assets. Reuse an existing model only when its semantics fit the concept. New model types require a reviewed implementation and tests. Authors must not embed arbitrary executable JavaScript in a chapter.

## Review and validation

Check the rendered website on a desktop and a tablet-size viewport. Check card links, contrast, keyboard focus, touch targets, diagram labels, mobile overflow and fallback text. Exercise the widget controls and compare the results with the explanation.

Automated checks test model calculations and the presence of assets and model markup in the built HTML. They do not prove browser rendering, accessibility or learning quality. Report unperformed checks.

## References

[Zensical customization](https://zensical.org/docs/customization/), [card grids](https://zensical.org/docs/authoring/grids/), [admonitions](https://zensical.org/docs/authoring/admonitions/), accessed 2026-12-08. Existing pinned renderer remains unchanged.
