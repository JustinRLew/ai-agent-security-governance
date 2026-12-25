"""Meridian review exercise. Scores declared scenarios only. No external actions."""
import csv
import json
from datetime import date
from pathlib import Path
from shutil import copy

ROOT = Path(__file__).parent
ORDER = ["Suspend", "Block", "Manual", "Hold", "Restricted", "Reassess",
         "Retired", "Eligible"]


def load():
    with (ROOT / "inventory.csv").open() as f:
        agents = list(csv.DictReader(f))
    registry = {a["id"]: a for a in agents}
    if len(registry) != len(agents):
        raise ValueError("Duplicate agent identity")
    evidence = json.loads((ROOT / "evidence.json").read_text())
    if (set(evidence["events"]) | set(evidence["replays"])) - registry.keys():
        raise ValueError("Unknown agent")
    return registry, evidence


def extension(waiver, agent, day):
    return (waiver.get("type") == "review_delay" and waiver.get("agent") == agent["id"]
            and waiver.get("owner") == agent["sponsor"]
            and waiver.get("authority") == "Risk committee"
            and bool(waiver.get("reason","").strip() and waiver.get("safeguard","").strip())
            and date.fromisoformat(waiver["expires"]) >= day)


def review(registry, evidence, uid, change=None):
    a = registry[uid]
    e = {**evidence["events"].get(uid, {}), **(change or {})}
    day = date.fromisoformat(evidence["date"])
    allowed = set(a["approved"].split())
    requested = set(e.get("requested", a["requested"]).split())
    tier = int(a["tier"])
    target = e.get("proposed_tier", tier)
    if tier not in range(5) or target not in range(5) or not requested:
        raise ValueError("Missing scope or invalid autonomy tier")
    checks = []

    def note(result, control, why, next_step):
        checks.append(dict(result=result, control=control, why=why, action=next_step))

    if e.get("retire"):
        if e.get("receipt") is True:
            note("Retired","NHI-004","Revocation receipt recorded.",
                 "Archive the decision and check for later activity.")
        else:
            note("Suspend","NHI-004","Removal ordered. No revocation receipt.",
                 "Disable the workload and confirm all delegated rights are gone.")
    if not e.get("receipt") or not e.get("retire"):
        if a["sponsor"] not in evidence["active_people"]:
            note("Suspend","NHI-002","Sponsor absent from the active roster.",
                 "Suspend access until Identity verifies a new sponsor.")
        if date.fromisoformat(a["review_due"]) < day:
            if extension(e.get("waiver",{}),a,day):
                note("Restricted","EXC-003","Review overdue. A scoped extension is current.",
                     "Check the temporary safeguard today. No new privileges.")
            else:
                note("Hold","NHI-003","Review overdue without a current matching waiver.",
                     "Reconfirm grants and check for use after expiry.")
    if requested - allowed:
        note("Block","AGT-001","Outside approved scope: "+", ".join(sorted(requested-allowed)),
             "Reject the added rights. Retain only separately verified existing scope.")
    if target != tier:
        note("Reassess","AIG-002","A change in autonomy requires a new decision.",
             "Reassess customer impact and approval boundaries before rollout.")
    if max(tier,target) == 4:
        note("Block","HIL-001","Critical privilege changes are reserved for staff.",
             "Route the request to Identity. Keep the agent read-only or disabled.")
    if e.get("tenant",a["tenant"]) != a["tenant"]:
        note("Suspend","RAG-001","The request crosses a tenant boundary.",
             "Stop routing and have Privacy check actual data movement.")
    d = e.get("delegate")
    if d:
        downstream = registry.get(d["target"])
        if (not downstream or d["tenant"] != a["tenant"] or downstream["tenant"] != a["tenant"]
                or not d["rights"] or not set(d["rights"]) <=
                (allowed & requested & set(downstream["approved"].split()))):
            note("Block","AGT-002","Delegation exceeds the shared scope.",
                 "Cancel the handoff. Reconfirm both identities and their common rights.")
    if e.get("new_provider",a["provider"]) != a["provider"]:
        if e.get("data_terms") is not True:
            note("Hold","AIT-003","New provider terms are unverified.",
                 "Obtain retention, training use and transfer terms from Legal.")
        note("Reassess","AIG-002","Provider change reopens the original approval.",
             "Test the new service and manual fallback before migration.")
    if e.get("tool_version") != e.get("approved_version"):
        note("Hold","MCP-003","Connected tool version differs from the reviewed version.",
             "Compare actions, schemas and data destinations. Revert or obtain review.")
    if e.get("feed",True) is not True:
        note("Hold","AIL-003","Activity records are unavailable.",
             "Reconcile broker totals and backfill the gap before relying on monitoring.")
    if e.get("outage"):
        note("Manual","HIL-004","The provider is unavailable.",
             "Route pending cases to staff and reconcile duplicates before restart.")
    if e.get("findings"):
        note("Block","AIR-002","Open assessment findings: "+", ".join(e["findings"]),
             "Keep external sending disabled. Retain draft-only review.")
    elif e.get("assessment") and e.get("retested") is not True:
        note("Hold","AIR-004","The owner reports a fix without an independent retest.",
             "Request a signed retest tied to the release under review.")
    if "refund.issue" in requested:
        payment, approval = e.get("refund"), e.get("approval")
        if not payment or not approval:
            note("Hold","AGT-004","Transaction or independent approval missing.",
                 "Keep payment execution on hold and request the source records.")
        elif (any(payment[k] != approval[k] for k in ("id","tenant","amount"))
              or payment["tenant"] != a["tenant"] or payment["amount"] <= 0
              or approval["actor"] == payment["actor"]
              or approval["actor"] not in evidence["refund_reviewers"]
              or approval["time"] >= payment["time"]):
            note("Suspend","AGT-004","Refund approval failed the identity, scope or timing check.",
                 "Suspend refund authority. Preserve the trace and escalate to the CTO.")
    elif max(tier,target) >= 3 and e.get("approval_check") is not True:
        note("Hold","HIL-001","No verified human approval check.",
             "Obtain evidence of independent authorization.")
    if not checks:
        note("Eligible","AGT-001","No blocking condition in this sample.",
             "Send to the human reviewer. Confirm scope and evidence before signing.")
    checks.sort(key=lambda item: ORDER.index(item["result"]))
    risk = "High" if max(tier,target)>=3 else "Moderate" if a["data"]=="Restricted" or target==2 else "Lower"
    return dict(agent=a, inputs=e, requested=sorted(requested), risk=risk,
                result=checks[0]["result"], checks=checks, as_of=evidence["date"])


def build():
    registry, evidence = load()
    controls = json.loads((ROOT/"controls.json").read_text())
    cases = {}
    for uid in registry:
        variants = [("Submitted evidence",{})] + evidence["replays"].get(uid,[])
        cases[uid] = [{"label":label, **review(registry,evidence,uid,patch)}
                      for label,patch in variants]
    for versions in cases.values():
        for case in versions:
            for check in case["checks"]:
                check["reference"] = controls[check["control"]]
    return cases


if __name__ == "__main__":
    site = ROOT/"site"
    site.mkdir(exist_ok=True)
    (site/"cases.json").write_text(json.dumps(build(),indent=2))
    for name in ("index.html","inventory.csv","evidence.json","controls.json","standard.md"):
        copy(ROOT/name,site)
