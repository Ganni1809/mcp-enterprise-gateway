from collections import deque
from datetime import datetime, timezone
from pathlib import Path
import json
from threading import Lock

POLICIES = json.loads(
    (Path(__file__).resolve().parents[1] / "data/sample.json").read_text()
)
ALLOW = {
    "viewer": {"list_policy_keys"},
    "analyst": {"list_policy_keys", "lookup_policy"},
}


class Gateway:
    def __init__(self):
        self.audit = deque(maxlen=500)
        self.lock = Lock()

    def invoke(self, role, tool, args):
        decision = "denied"
        try:
            if tool not in ALLOW.get(role, set()):
                raise PermissionError("Tool not allowed for role")
            if tool == "list_policy_keys" and args == {}:
                decision = "allowed"
                return {"keys": sorted(POLICIES)}
            if (
                tool == "lookup_policy"
                and set(args) == {"key"}
                and isinstance(args["key"], str)
                and args["key"] in POLICIES
            ):
                decision = "allowed"
                return {"key": args["key"], "value": POLICIES[args["key"]]}
            raise ValueError("Invalid tool arguments")
        finally:
            with self.lock:
                self.audit.append(
                    {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "role": role,
                        "tool": tool,
                        "decision": decision,
                    }
                )

    def records(self):
        with self.lock:
            return list(self.audit)


gateway = Gateway()
