# Exercise solution: Turn direct calls into events

The registration publishes `MemberRegistered`. The bus passes it to three queues: card printer, newsletter and statistics. The member number is still a direct answer, because the member waits for it. One price: the card printer learns about the member after a short delay, and one registration must be traced across several services.
