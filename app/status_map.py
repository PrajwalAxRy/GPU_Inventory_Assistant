"""Normalizes free-text status into a small set of canonical categories.

The original text is ALWAYS preserved alongside the normalized value (never
overwritten). Anything that doesn't match a known vocabulary word is bucketed
as 'requires_review' rather than guessed at — per the no-fabrication rule.
"""
from __future__ import annotations

CANONICAL_LABELS = {
    "requested": "Requested",
    "approved": "Approved",
    "ordered": "Ordered",
    "received": "Received",
    "tagged": "Tagged",
    "handed_over": "Handed Over",
    "awaiting_response": "Awaiting Response",
    "yet_to_be_delivered": "Yet to be Delivered",
    "unavailable": "Unavailable",
    "unscheduled": "Unscheduled",
    "not_provided": "Not Provided",
    "requires_review": "Requires Review",
}


def normalize_requirement_status(status_raw, quarter_raw=None) -> str:
    """Normalize a Master Timeline status string. Quarter is checked separately
    for the 'Unscheduled' timeline flag (see is_unscheduled)."""
    if status_raw is None or str(status_raw).strip() == "":
        return "not_provided"
    s = str(status_raw).strip().lower()

    if s.startswith("http"):
        return "requires_review"
    if "awaiting" in s:
        return "awaiting_response"
    if s == "approved":
        return "approved"
    if s == "tagged":
        return "tagged"
    if s in ("ordered", "order placed") or "order placed" in s:
        return "ordered"
    if "already in inventory" in s:
        return "requires_review"  # inferred from remarks, not a formal status - needs review
    if "no details shared" in s or "not available" in s or "not shared" in s:
        return "requires_review"
    return "requires_review"


def normalize_received_status(status_raw) -> str:
    if status_raw is None or str(status_raw).strip() == "":
        return "not_provided"
    s = str(status_raw).strip().lower()

    if s == "received":
        return "received"
    if s in ("no stock", "not available"):
        return "unavailable"
    if "waiting for" in s:
        return "awaiting_response"
    # Date-like free text ("15th July", "Delivery before 24th June", "30th July")
    if any(tok in s for tok in ("delivery before", "th july", "st july", "nd july", "rd july")) or _looks_like_date(s):
        return "yet_to_be_delivered"
    return "requires_review"


def _looks_like_date(s: str) -> bool:
    import re
    return bool(re.search(r"\d{1,2}(st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", s))


def is_unscheduled(quarter_raw) -> bool:
    return str(quarter_raw).strip().lower() == "unscheduled"


def asset_evidence_flags(current_status_asset_detail) -> dict:
    """Sub-flags derived from the free-text 'Current Status / Asset Detail'
    column in Received Status — the only place tagging/handover evidence lives."""
    if not current_status_asset_detail:
        return {"tagged": False, "handed_over": False, "received_location": None}
    s = str(current_status_asset_detail)
    sl = s.lower()
    return {
        "tagged": "tagged" in sl,
        "handed_over": any(k in sl for k in ("handed over", "handed-over", "collected by", "given to")),
        "received_location": _extract_location(s) if "received in" in sl else None,
    }


def _extract_location(s: str):
    import re
    m = re.search(r"received in\s+([A-Za-z ]+)", s, re.IGNORECASE)
    return m.group(1).strip() if m else None
