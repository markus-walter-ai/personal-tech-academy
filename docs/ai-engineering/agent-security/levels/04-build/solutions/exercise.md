# Exercise solution

In Guard.__init__ add max_private_reads=5 and self.private_reads = 0. In _decide, before the effect checks: if tool.private and self.private_reads >= self.max_private_reads: return Decision('deny', 'too many private reads'). In record_result: if tool.private: self.private_reads += 1.

In run(), after asking: answer = approve(name, args); guard._audit(name, args, Decision('approved' if answer else 'refused', 'person decided')).

Tests: run a change_address call with approve returning False and assert the second audit line has action 'refused'; run six get_order calls and assert the last event starts with 'blocked get_order: too many private reads'. Result when this solution was run on 2026-12-12: 10 passed.
