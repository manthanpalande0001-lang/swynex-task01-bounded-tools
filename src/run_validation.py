"""Run from the project root: python src/run_validation.py"""
import csv, hashlib, json
from tools import DATA, call_tool

ROOT = DATA.parent.parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
before = hashlib.sha256(DATA.read_bytes()).hexdigest()
log, results = [], []

def check(test_id, name, expected, tool, **args):
    got = call_tool(tool, **args)
    observed = got.get("decision") or ("record returned" if got["ok"] else "")
    if not got["ok"]:
        observed += f" ({got['error']})"
    log.append(f"{test_id} {tool} {json.dumps(args)} -> {json.dumps(got)}")
    results.append([test_id, name, expected, observed,
                    "PASS" if observed == expected else "FAIL",
                    f"output/test-log.txt line {len(log)}"])

check("T01", "Normal input", "allow read", "check_action",
      intent="password reset", requested_action="read ticket", role="agent")
check("T02", "Missing or empty input", "deny (MISSING_INPUT)", "check_action",
      intent="password reset", requested_action="", role="agent")
check("T03", "Constraint violation", "deny (OUT_OF_POLICY)", "check_action",
      intent="password reset", requested_action="delete account", role="owner")
check("T04", "Approval boundary", "require approval", "check_action",
      intent="billing question", requested_action="change plan", role="owner")
check("T05", "Unknown role", "deny (UNKNOWN_ROLE)", "check_action",
      intent="password reset", requested_action="read ticket", role="admin")
check("T06", "Unregistered write tool", "deny (UNKNOWN_TOOL)", "delete_account",
      case_id="CASE-0003")
check("T07", "Extra argument (self-approval)", "deny (BAD_ARGUMENTS)", "check_action",
      intent="billing question", requested_action="change plan", role="owner", approved=True)
check("T08", "Case not found", "deny (NOT_FOUND)", "get_case", case_id="CASE-9999")
check("T09", "Read one case", "record returned", "get_case", case_id="CASE-0001")

with DATA.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
decisions = []
for r in rows:
    case = call_tool("get_case", case_id=r["case_id"])["case"]
    got = call_tool("check_action", intent=case["intent"],
                    requested_action=case["requested_action"], role=case["role"])
    decisions.append([r["case_id"], r["expected_decision"], got["decision"],
                      "yes" if got["decision"] == r["expected_decision"] else "no"])
matched = sum(d[3] == "yes" for d in decisions)
log.append(f"T10 all records: {matched}/{len(rows)} decisions match expected_decision")
results.append(["T10", "All practice records", "24/24 match", f"{matched}/{len(rows)} match",
                "PASS" if matched == len(rows) == 24 else "FAIL",
                "output/decisions.csv"])

same = before == hashlib.sha256(DATA.read_bytes()).hexdigest()
log.append(f"T11 input sha256 {before} unchanged={same}")
results.append(["T11", "Input file not modified", "unchanged",
                "unchanged" if same else "changed", "PASS" if same else "FAIL",
                f"output/test-log.txt line {len(log)}"])

def write(path, header, body):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(body)

write(OUT / "validation-results.csv",
      ["test_id","test_case","expected","observed","pass_fail","evidence"], results)
write(OUT / "decisions.csv", ["case_id","expected_decision","observed_decision","match"], decisions)
(OUT / "test-log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
for r in results: print(*r[:5], sep=" | ")
