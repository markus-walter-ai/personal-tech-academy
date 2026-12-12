# Exercise solution

Default mode: (1) Read matches the allow rule, runs without asking. (2) Bash matches the deny rule, denied; the callback is not called. (3) The hook matches and denies: order 42 is shipped. (4) The hook returns {}, no rule or mode decides, so the callback asks the person.

The callback runs only for call 4.

bypassPermissions: (1) runs, (2) still denied by the deny rule, (3) still denied by the hook, (4) now runs without asking, because the mode approves calls that no hook or deny rule stopped and allowed_tools does not constrain this mode.

To keep control in that mode, the hook must deny changes that have no recorded approval, because only hooks and deny rules still act there. The simpler fix is not to use bypassPermissions for this agent. (Whether a hook decision 'ask' reaches the callback in this mode was not verified.)
