# Academy writing standard

> [CONTENT_RULES.md](CONTENT_RULES.md) has priority. This guide is a recommendation. The language of new content is English.

Default language: English. Use the same language for lessons, diagrams, exercises, questions, solutions, glossary entries and new agent-generated learning tasks. Existing German material can remain during migration. Do not mark it as migrated until it is reviewed.

## Simplified Technical English (STE) inspired style

This is an Academy style based on ASD-STE100 Issue 9 (January 2025). It is not a claim of full ASD-STE100 compliance or certification. Full compliance also requires the controlled dictionary and all applicable writing rules. Do not copy or redistribute the official dictionary.

1. Prefer familiar, precise words. Use the same term for the same concept.
2. Use one main idea per sentence. Target at most 25 words for descriptions and 20 words for instructions. Treat longer sentences as review findings. Keep exact commands, identifiers and quotations intact.
3. Prefer active voice. Name the component that performs the action.
4. Use short paragraphs. At topic and level entry, start with the general concept and why it matters. At a labeled example or lab step, start with the problem or concrete result. Explain cause and effect in separate sentences.
5. Give one action per instruction. State its condition before the action, when necessary.
6. Explain technical terms when they first matter. Do not replace official names with vague synonyms. Expand unfamiliar abbreviations.
7. Give concrete examples, actual values and small diagrams. Clearly label assumptions and sample output.
8. Avoid idioms, filler, stacked nouns, unnecessary adjectives and long subordinate clauses.
9. Do not remove technical facts, conditions or limits to make the prose shorter. Simple language is not shallow content.

## Definition boxes

Use the native Zensical admonition format. See templates/unit/definition.md.

    !!! note "Definition: Reconciliation"

        Reconciliation is the repeated process of checking the current state against the desired state.

        **Example:** A controller finds two Pods when three should exist. It requests a replacement Pod.

A box must define one important new concept in one or two short sentences. Add a concrete example when useful. Add a boundary if the term is easy to confuse with another. Introduce a term at or before its first substantial use. Do not require a separate glossary page to understand the chapter. If several terms are needed, use separate boxes. Use the same spelling and meaning in lessons, diagrams and assessment rubrics. A short reminder is acceptable in a self-contained level. Do not turn every paragraph into a box.

Definition boxes use Markdown and the existing renderer, not a new custom engine. A reader must still understand the main narrative in order.

## Review

Read the page once from top to bottom. Check whether a developer new to the technology understands each sentence without external research. Check the first use of new terms, sentence length, actor/action/result, consistent terminology and the learning objectives. Check the examples and limits against primary sources. Review the rendered definition boxes separately from the source. Report untested rendering and any necessary exception. Do not claim STE compliance based on a readability score or AI self-review.

## Sources

Consulted 2026-12-08:
- [Official ASD-STE100 overview](https://www.asd-ste100.org/about_STE.html)
- [Official STE FAQ](https://www.asd-ste100.org/STE_faq.html)
- [tekom presentation about STE](https://jahrestagung.tekom.de/tagungsprogramm/detail/asd-ste100-simplified-technical-english-a-controlled-natural-language-beyond-aerospace-and-defence)
- [AusSTE summary of writing principles](https://www.ausste.com.au/about-ste/)
- [Zensical admonitions](https://zensical.org/docs/authoring/admonitions/)

Before committing learning material, use verify-learning-content to read the final lesson in context. Record a concrete comprehension finding or evidence for the language check. Correct blocking ambiguities and reread the revision. The check is not a formal ASD-STE100 certification.

## Plain and direct (Learning Design v3)

These rules come first. They make the STE rules above concrete.

1. **Say it, then stop.** State a fact once. Do not add a disclaimer to every example.
2. **Short.** Target 15 words per sentence, at most 20. At most 4 sentences per paragraph.
3. **One new idea per paragraph.** At most 2 new terms per lesson step.
4. **Familiar words first.** Write "prove who you are" before "authenticate". Then give the official term in a definition box.
5. **No unused acronyms.** If an acronym appears only once, write the full words instead.
6. **Concrete beats abstract.** Prefer "Order Service returns order 42" to "the resource server returns the requested resource".
7. **Limits in one place.** Put the most important limit of a step in its single warning box, not spread over every paragraph.
8. **Talk to the reader.** Use "you" in instructions and questions.

Before and after:

| Before | After |
|---|---|
| "The key identifies a registered caller by possession. It does not prove which running process actually holds it." | "Whoever has the key counts as the caller. If someone copies the key, they can pretend to be you." |
| "This is a trade-off, not an automatic security guarantee." | (delete; the warning box already states the limit) |
| "Both requests must use HTTPS (HTTP over Transport Layer Security)." | "Always send credentials over an encrypted connection (HTTPS)." |

## Orientation before examples

Use the entry contract in LEARNING_DESIGN.md v3 (section 2). The first paragraph is a direct answer, not a fictional scenario. Give an overview of related concepts in familiar words before a detailed vocabulary list. Expand abbreviations on first substantial use; recognition-only names in a clearly explained overview may be deferred. Put a plain explanation immediately before technical details. Explicitly label a fictional example, introduce its actors, and say what the example will demonstrate. Prefer short paragraphs and a few meaningful categories to a large undifferentiated table.

## Explain causes before adding technologies

Apply DID-33–35. After the overview, state the intended result and the smallest baseline that cannot achieve it. Explain why the first correction helps and what it does not solve. Do not use a list of technology names as a causal explanation. A short meaningful example and contrast are more valuable than unexplained vocabulary. Label recognition-only names and deferred work explicitly.
