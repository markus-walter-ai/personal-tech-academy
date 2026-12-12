"""A policy layer between the model and the tools (lab for Agent security, Level 4).

The model proposes tool calls. The guard decides: allow, ask a person, or deny.
The decision is made in code, never by the model.
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse


@dataclass(frozen=True)
class Tool:
    name: str
    effect: str                     # "read", "change" or "external"
    private: bool = False           # result contains private data
    untrusted: bool = False         # result contains text from outside
    arg_rules: dict = field(default_factory=dict)  # argument name -> regex


@dataclass
class Decision:
    action: str                     # "allow", "ask" or "deny"
    reason: str


class Guard:
    def __init__(self, tools: list[Tool], allowed_hosts: set[str], audit_path: Path):
        self.tools = {t.name: t for t in tools}
        self.allowed_hosts = allowed_hosts
        self.audit_path = Path(audit_path)
        self.seen_private = False
        self.seen_untrusted = False

    def check(self, name: str, args: dict) -> Decision:
        decision = self._decide(name, args)
        self._audit(name, args, decision)
        return decision

    def _decide(self, name: str, args: dict) -> Decision:
        tool = self.tools.get(name)
        if tool is None:
            return Decision("deny", f"unknown tool {name}")
        for arg, pattern in tool.arg_rules.items():
            if not re.fullmatch(pattern, str(args.get(arg, ""))):
                return Decision("deny", f"invalid argument {arg}")
        if "url" in args and urlparse(args["url"]).hostname not in self.allowed_hosts:
            return Decision("deny", "host not on the allowlist")
        if tool.effect == "external" and self.seen_private and self.seen_untrusted:
            return Decision("deny", "lethal trifecta: private data and untrusted content in context")
        if tool.effect in ("change", "external"):
            return Decision("ask", "needs human approval")
        return Decision("allow", "read-only tool")

    def record_result(self, name: str, result: str) -> str:
        """Update what the context contains, and mark untrusted text as data."""
        tool = self.tools[name]
        self.seen_private |= tool.private
        if tool.untrusted:
            self.seen_untrusted = True
            return f"<untrusted_data>\n{result}\n</untrusted_data>"
        return result

    def _audit(self, name: str, args: dict, decision: Decision) -> None:
        entry = {"tool": name, "args": args, "action": decision.action, "reason": decision.reason}
        with self.audit_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def run(proposed_calls, guard: Guard, tools_impl: dict, approve) -> list[str]:
    """Run tool calls proposed by a (fake) model through the guard. Returns an event log."""
    events = []
    for name, args in proposed_calls:
        decision = guard.check(name, args)
        if decision.action == "ask" and not approve(name, args):
            decision = Decision("deny", "person refused")
        if decision.action in ("allow", "ask"):
            guard.record_result(name, tools_impl[name](**args))
            events.append(f"ran {name}")
        else:
            events.append(f"blocked {name}: {decision.reason}")
    return events
