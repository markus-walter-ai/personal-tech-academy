# Review – Complete Kubernetes English course

## Scope and design

Base: merged PR #8, revision 49fdae647b0c3354411df38c848bdd20d167fd07. Read the writing standard, learning design, AGENTS, all 18 skills, relevant requirements, templates, schemas and existing Kubernetes content. No new didactic approach or new dependencies are introduced. Existing rules remain mandatory.

Level 2–5 main chapters are rewritten as self-contained technical chapters. The main chapters contain definitions, worked examples, diagrams, checks and optional practice. All existing Kubernetes exercise and question IDs, rubric point values, links and topic IDs are retained. The 15 optional units, three starter lessons, four subtopic overviews and lab README are migrated to English. The subtopics do not gain separate levels in this PR. Existing non-Kubernetes content is outside scope.

## Research

Official Kubernetes Basics and component documentation informed the sequence from deployment to observation, scaling and updating. Official object, controller, Deployment, Service, EndpointSlice, probe and resource pages support the main technical explanations. HPA, disruption, topology, RBAC, network policy, service account, multi-tenancy, persistent storage, etcd and production environment references support Levels 4 and 5. Minikube and kind documentation support the existing learning environments. Sources were accessed on 2026-12-08. The external playground page required JavaScript; its interactive session was not verified. All chapters are original teaching explanations, not copied tutorials.

## Checks and limitations

Author review only. The new reading chapters do not require installation. Example outputs and enterprise requirements are illustrative. No new cluster, browser, independent technical review or actual learner test was performed during authoring. Full ASD-STE100 compliance is not claimed. Existing lab code is unchanged. Check the PR build, rendered definition boxes and actual learner experience before approving the new chapters. The generic learning-plan and reference-system pages outside the Kubernetes subtree may still contain German legacy text until their own migration.
