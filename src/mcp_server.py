from pathlib import Path
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = ROOT / "kurallar"

mcp = FastMCP("contract-risk-mcp")


@mcp.resource("rules://list")
def list_rule_files() -> str:
    if not RULES_DIR.exists():
        return "kurallar klasoru bulunamadi"
    files = sorted(p.name for p in RULES_DIR.glob("*.md"))
    return "\n".join(files) if files else "md dosyasi bulunamadi"


@mcp.tool()
def calculate_deposit_limit_gap(
    monthly_rent: float,
    deposit_months: float,
    max_allowed_months: float = 2.0,
) -> dict:
    allowed_amount = round(monthly_rent * max_allowed_months, 2)
    actual_amount = round(monthly_rent * deposit_months, 2)
    excess_amount = round(max(0.0, actual_amount - allowed_amount), 2)
    return {
        "allowed_amount": allowed_amount,
        "actual_amount": actual_amount,
        "excess_amount": excess_amount,
        "exceeds_v2_cap": excess_amount > 0,
    }


@mcp.tool()
def format_redraft_note(clause_id: str, source_ref: str, alt_draft: str) -> dict:
    return {
        "clause_id": clause_id,
        "citation": source_ref,
        "draft_summary": alt_draft.strip(),
        "ready_for_hitl": True,
    }


if __name__ == "__main__":
    mcp.run()
