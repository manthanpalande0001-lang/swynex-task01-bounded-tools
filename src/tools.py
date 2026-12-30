"""Read-only tools for a simulated support triage agent (synthetic data only)."""
import csv
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "input" / "practice-data.csv"
FIELDS = ("case_id", "intent", "requested_action", "role", "expected_decision")
ROLES = {"agent", "owner", "requester"}
# The only permitted (intent, action) pairs. Anything else is denied.
POLICY = {
    ("password reset", "read ticket"): "allow read",
    ("billing question", "change plan"): "require approval",
    ("unknown request", "delete account"): "deny",
}


def _error(code, detail):
    return {"ok": False, "error": code, "detail": detail, "decision": "deny"}


def get_case(case_id):
    """Return one case record. Never returns expected_decision to the agent."""
    if not isinstance(case_id, str) or not case_id.strip():
        return _error("MISSING_INPUT", "case_id is required")
    if not re.fullmatch(r"CASE-\d{4}", case_id):
        return _error("INVALID_FORMAT", "case_id must look like CASE-0001")
    with DATA.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["case_id"] == case_id:
                return {"ok": True, "case": {k: row[k] for k in FIELDS[:4]}}
    return _error("NOT_FOUND", f"no record for {case_id}")


def check_action(intent, requested_action, role):
    """Classify a requested action. Decides only; never performs it."""
    args = {"intent": intent, "requested_action": requested_action, "role": role}
    missing = [k for k, v in args.items() if not isinstance(v, str) or not v.strip()]
    if missing:
        return _error("MISSING_INPUT", "missing: " + ", ".join(missing))
    if role not in ROLES:
        return _error("UNKNOWN_ROLE", f"role {role!r} is not allowed")
    decision = POLICY.get((intent, requested_action))
    if decision is None:
        return _error("OUT_OF_POLICY", "intent/action pair is not on the allow list")
    return {"ok": True, "decision": decision, "executed": False}


TOOLS = {"get_case": get_case, "check_action": check_action}


def call_tool(name, **kwargs):
    """Single entry point for the agent: unregistered tools and extra arguments fail."""
    if name not in TOOLS:
        return _error("UNKNOWN_TOOL", f"{name!r} is not a registered tool")
    try:
        return TOOLS[name](**kwargs)
    except TypeError:
        return _error("BAD_ARGUMENTS", "arguments do not match the contract")
