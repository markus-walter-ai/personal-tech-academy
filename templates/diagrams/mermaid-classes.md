# Mermaid role classes (LEARNING_DESIGN.md section 6)

Copy the class lines you need to the end of a flowchart. Colors follow the VISUAL_DESIGN.md palette; text stays dark on light fills, also in dark mode.

```text
classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

| Class | Use for | Example |
|---|---|---|
| `caller` | the program that sends the request | Billing Service |
| `service` | the protected system | Order Service |
| `authority` | a trusted third party | authorization server, certificate authority, IAM |
| `infra` | supporting parts | gateway, cache, platform |
| `fail` | a rejected result or an attacker | 401, stolen token |
| `ok` | a successful result | 200 |

Example:

```text
flowchart LR
    B[Billing Service] -->|token| O[Order Service]
    O --> R[200]
    class B caller
    class O service
    class R ok
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```
