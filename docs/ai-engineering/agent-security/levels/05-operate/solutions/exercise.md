# Exercise solution

Cause: read_supplier_docs was added without untrusted=True. Sessions that also read reviews hit the trifecta rule (the 18 denials); sessions that read only supplier docs and orders did not, so 3 emails ran after approval.

Contain: turn off read_supplier_docs with its flag (or send_email if unsure); hide the poisoned supplier documents; if credentials could be involved, rotate them.

Check: reconstruct the 3 traces; read the email recipients and bodies in the audit log; list which customer data was read before each email; follow the data protection process if data left.

Prevent: mark the tool as untrusted and require a second-person metadata review for every new tool; add the supplier-doc attack to the regression test set; alert on send_email after any new tool.
