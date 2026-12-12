# Exercise solution

Injection: direct, a manager types instructions that bypass rules; indirect, any stranger sends an email whose text instructs the assistant.

Trifecta: private data (search_customer_db), untrusted content (read_inbox), external communication (send_email to any address, fetch_url to any host). All three are present, so an email can make the assistant leak customer data.

Excessive agency: functions, full database search although the task needs only a few fields; permissions, send_email to any address; autonomy, emails are sent and deleted without approval.

Changes: replace search_customer_db with a lookup of one customer by ID; allow send_email only to internal addresses or with approval showing the full text; restrict fetch_url to an allowlist or remove it; require approval for delete_email; mark inbox content as untrusted data.
