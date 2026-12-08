# {{topic}} – Level {{level}}

Use English and WRITING_STANDARD.md. Insert visible definition boxes with templates/unit/definition.md when new technical terms first matter. Keep all explanations needed for the learning goal on this page.

Start with a useful technical explanation, not a table of links.

## The problem
Explain the concrete problem in the reference system.
## How it works
Explain one idea at a time. Define terms before substantial use. Use small examples, diagrams and clear actors and actions.
## Example and limits
Show a worked example, failure cases and common mistakes.
## Check your understanding
Give in-page questions and answers that the reader can reveal after a first attempt.
## Summary
Connect the concepts and state the observable outcomes.
## Optional practice and next steps
Link exercises, interview questions, assessment, deeper units and the next level. Preserve all IDs.
## Sources
Primary sources, date, scope and untested examples.

Acceptance: the reader can understand the core material without following a link. Review sentence length and definition coverage.

Presentation: follow VISUAL_DESIGN.md. Use native cards only for navigation and summaries. Keep the actual explanation visible. Use templates/unit/interactive-example.md for a suitable registered model; always preserve a static example. Do not add arbitrary scripts or external dependencies.

Concrete examples: for relevant architecture principles and patterns, apply DID-26. Insert the generic example first, followed by the AWS mapping using templates/unit/concrete-technology-example.md. Keep the same scenario. Record exceptions explicitly. Include verified sources and limits.

Diagrams (DID-27): choose templates/unit/diagram-mermaid.md for simple flows and sequences or templates/unit/diagram-svg.md for important explanatory figures. Prefer templates/unit/diagram-compare-svg.md for before/after comparisons. Add local SVG assets, alt text, caption and explanatory prose; validate source and built references and review actual rendering.

Pre-commit gate (DID-28 / RES-10): review the complete resulting content with verify-learning-content. Check a concrete minimal worked example where the page teaches a concept, learner comprehension, visual explanation, structure, technical accuracy and transfer. Repair blocking findings before committing. Save the final evidence receipt using templates/review/learning-verification.json; never copy placeholder evidence as a pass.
