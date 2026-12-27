# Architecture Documentation: arc42 and C4

## What it is

Architecture documentation explains how a system is built and how its parts work together. It helps people and AI agents to change the system safely. Two open aids are common. **arc42** is an outline with twelve chapters. **C4** is a way to draw a system at different zoom levels. They fit together: arc42 orders the text, and C4 supplies pictures.

!!! tip "Key idea"

    arc42 tells you what to write and where. C4 tells you how to draw it.

## Overview

```mermaid
flowchart TD
    D[Architecture document] --> T[Text outline:<br/>arc42]
    D --> P[Pictures:<br/>C4]
    P --> M[Written as text:<br/>Mermaid or PlantUML]
    class T,P authority
    class M infra
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*How do the three relate?* arc42 is the outline, C4 is the drawing method, and Mermaid or PlantUML is the drawing tool.

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do you describe a system with few pages and few pictures? | 25 min |

The [overview topic](../index.md) shows how this fits with specs, contracts and decisions.

## C4 pictures at a glance

| Picture | Question |
|---|---|
| System context | Who uses the system, and which systems are its neighbors? |
| Container | Which applications and data stores exist? |
| Component | Which parts are inside one application? |
| [Deployment](#c4-deployment-diagram-where-does-it-run) | On which servers or cloud services does it all run? |

## C4 deployment diagram: where does it run?

A container picture says: "There is an Order Service and a database." A **deployment diagram** adds: "In production, two copies of the Order Service run in a cluster. The database runs once, on its own server."

```mermaid
flowchart TD
    subgraph C[Container cluster]
        O1[Order Service<br/>copy 1]
        O2[Order Service<br/>copy 2]
    end
    subgraph S[Database server]
        D[(Order database)]
    end
    C -->|stores orders| S
    class O1,O2,D service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*What runs where in production?* The large boxes are the places. C4 calls them deployment nodes. The small boxes are the running applications and data stores.

You use this picture to find weak points. If one copy of the Order Service fails, the other one continues. If the database fails, all orders stop. Draw one picture per environment, for example production and test.

[Read the full explanation](levels/01-understand/index.md#step-4-what-does-a-c4-deployment-diagram-show) with the load balancer, a comparison of three environments and an AWS example.

## Quick reference: the twelve arc42 chapters

| Chapter | Content | Useful picture or file |
|---|---|---|
| 1 Introduction and goals | main tasks, quality goals | |
| 2 Constraints | rules you cannot change | |
| 3 Context and scope | neighbors and interfaces | C4 system context |
| 4 Solution strategy | the main ideas | |
| 5 Building block view | the parts | C4 container, component |
| 6 Runtime view | important flows | sequence diagram |
| 7 Deployment view | where it runs | [C4 deployment diagram](#c4-deployment-diagram-where-does-it-run) |
| 8 Crosscutting concepts | rules for all parts | |
| 9 Architectural decisions | why | [decision records](../decision-records/index.md) |
| 10 Quality requirements | measurable targets | [specs](../spec-driven-development/index.md) |
| 11 Risks and technical debt | known problems | |
| 12 Glossary | important terms | |
