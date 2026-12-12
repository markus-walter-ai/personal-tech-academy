# Exercise solution

After the first invoke: log = ['understand', 'lookup'] (approve has not returned yet). The caller receives __interrupt__ with value {'question': 'Change order 43 to Hill Street 3?'}; get_state(cfg).next == ('approve',).

After Command(resume=True): log = ['understand', 'lookup', 'approve', 'change']; the order has the new address; the audit list contains 'asked' twice.

Reason: on resume LangGraph runs the approve node again from the start; interrupt then returns True. Code before interrupt runs twice. Fix: write the audit entry in a separate node before approve, or key the entry by thread ID so a repeat does nothing.
