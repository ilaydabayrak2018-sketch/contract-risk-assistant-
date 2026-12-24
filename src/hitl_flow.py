import json
import time
from pathlib import Path
import httpx
from .mcp_server import calculate_deposit_limit_gap, format_redraft_note

ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = ROOT / "logs"
API_BASE = "http://127.0.0.1:8001"


def execute_with_hitl(
    clause_id: str,
    decision: str,
    monthly_rent: float = 15000.0,
    deposit_months: float = 3.0,
) -> dict:
    decision = decision.strip().lower()
    if decision not in {"onay", "ret"}:
        raise ValueError("Karar 'onay' veya 'ret' olmalı.")

    source_ref = "kira_rehberi_v2_ek_protokol.md#MADDE-KIRA-V2-01"
    alt_draft = "Güvence bedeli güncel v2.0 üst sınırına (en fazla 2 aylık kira) çekilmelidir."

    gap_calc = calculate_deposit_limit_gap(monthly_rent, deposit_months)
    note = format_redraft_note(clause_id, source_ref, alt_draft)

    api_events = []
    with httpx.Client(timeout=5.0) as client:
        for test_id in (clause_id, "MISSING_999", "ERR500"):
            r = client.get(f"{API_BASE}/clauses/{test_id}")
            api_events.append({"endpoint": f"GET /clauses/{test_id}", "status_code": r.status_code})

        if decision == "onay":
            post_r = client.post(
                f"{API_BASE}/reviews",
                json={
                    "clause_id": clause_id,
                    "risk_level": "yuksek",
                    "source_ref": source_ref,
                    "alt_draft": note["draft_summary"],
                    "approved_by": "gizem_reviewer",
                },
            )
            api_events.append(
                {
                    "endpoint": "POST /reviews",
                    "status_code": post_r.status_code,
                    "body": post_r.json(),
                }
            )
            action_taken = post_r.status_code == 201
            approval_status = "approved"
        else:
            api_events.append({"endpoint": "POST /reviews", "status_code": None, "skipped": True})
            action_taken = False
            approval_status = "rejected"

    record = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "step": "step_5_mcp_api_hitl",
        "clause_id": clause_id,
        "mcp_tools_used": ["calculate_deposit_limit_gap", "format_redraft_note"],
        "tool_outputs": {"deposit_gap": gap_calc, "redraft_note": note},
        "api_events": api_events,
        "human_approval": {
            "required": True,
            "decision": decision,
            "status": approval_status,
            "action_taken": action_taken,
        },
    }

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    with (LOGS_DIR / "traces.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record


if __name__ == "__main__":
    print("RET:", execute_with_hitl("T01", "ret")["human_approval"])
    print("ONAY:", execute_with_hitl("T01", "onay")["human_approval"])
