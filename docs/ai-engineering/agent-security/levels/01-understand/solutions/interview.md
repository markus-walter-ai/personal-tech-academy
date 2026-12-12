# Interview solution

The core risk is prompt injection, directly from users or indirectly through data the agent reads, and there is no reliable way to prevent it. So I limit what a misled agent can do. I avoid the lethal trifecta of private data, untrusted content and external communication in one session. I avoid excessive agency: few task-shaped tools, narrow permissions, and approval for high-impact actions. Defenses sit in code and rights, not only in the prompt: allowlists, scoped credentials, marked external content, monitoring.
