# Exercise solution

A central spec repository fits. The teams keep their five repositories, their releases and the restricted access. A monorepo would mix the access rights and needs a migration.

The central repository holds product requirements, shared architecture and shared decisions. Each component keeps its own specs, contracts and local decisions, and names product IDs with "Fulfills".

Disadvantage: a change of a product rule needs a review in the central repository and another one in each affected component.

Check: the pipeline lists product IDs that no component names, and component IDs that point to a missing product ID.
