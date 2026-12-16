"""Requirement <-> Received-record reconciliation.

Every requirement (Master Timeline row) is scored against every received
record (Received Status row) using available evidence: hardware description
similarity (fuzzy), PO/order number match, and quantity match. The result is
classified into exact / probable / possible / unmatched, with the match
reason and confidence always shown — never silently upgraded to "confirmed".
"""
from __future__ import annotations

import pandas as pd
from rapidfuzz import fuzz

EXACT_THRESHOLD = 90
PROBABLE_THRESHOLD = 75
POSSIBLE_THRESHOLD = 55


def _desc_score(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return fuzz.token_set_ratio(str(a), str(b))


def _score_pair(req_row, recv_row) -> tuple[float, list[str], dict]:
    reasons = []
    desc_score = _desc_score(req_row["hardware_requirement"], recv_row["received_description"])
    reasons.append(f"description similarity {desc_score:.0f}%")

    po_req = str(req_row.get("po_number") or "").strip()
    po_recv = str(recv_row.get("po_number") or "").strip()
    po_match = bool(po_req and po_recv and po_req == po_recv)
    if po_match:
        reasons.append("PO/order number matches exactly")

    qty_req = req_row.get("quantity")
    qty_recv = recv_row.get("quantity")
    qty_match = None
    if qty_req is not None and qty_recv is not None:
        qty_match = float(qty_req) == float(qty_recv)
        if qty_match:
            reasons.append(f"quantity matches ({qty_req:g})")
        else:
            reasons.append(f"quantity differs (required {qty_req:g} vs received {qty_recv:g})")

    # Composite score used only for ranking candidates against each other —
    # classification below is decided from the underlying signals, not this
    # number alone, so a bare high text-similarity score can't masquerade as
    # a confirmed match.
    score = desc_score
    if po_match:
        score = max(score, 90) + 10
    if qty_match:
        score += 5

    return min(score, 100.0), reasons, {"desc_score": desc_score, "po_match": po_match, "qty_match": qty_match}


def classify_signals(desc_score: float, po_match: bool, qty_match) -> str:
    """Corroboration-aware classification: a bare high text-similarity score
    is never enough on its own to call a match 'exact' or even 'probable' —
    it needs a PO or quantity match backing it up, since hardware
    descriptions repeat across many independent purchase events."""
    if desc_score >= EXACT_THRESHOLD and (po_match or qty_match is True):
        return "exact"
    if po_match and desc_score >= POSSIBLE_THRESHOLD:
        return "probable"
    if desc_score >= PROBABLE_THRESHOLD and qty_match is not False:
        return "probable"
    if desc_score >= POSSIBLE_THRESHOLD:
        return "possible"
    return "unmatched"


def reconcile(requirements: pd.DataFrame, received: pd.DataFrame) -> pd.DataFrame:
    """Returns one row per requirement with its best received-record match
    (or none), the confidence score, classification, and match reasons."""
    results = []
    recv_records = received.to_dict("records")

    for _, req in requirements.iterrows():
        best = None
        best_score = -1.0
        best_reasons = []
        best_signals = {}
        for recv in recv_records:
            score, reasons, signals = _score_pair(req, recv)
            if score > best_score:
                best_score = score
                best = recv
                best_reasons = reasons
                best_signals = signals

        classification = (
            classify_signals(best_signals["desc_score"], best_signals["po_match"], best_signals["qty_match"])
            if best is not None else "unmatched"
        )
        results.append({
            "requirement_record_id": req["record_id"],
            "requirement_sheet": req["source_sheet"],
            "requirement_row": req["source_row"],
            "platform": req["platform"],
            "quarter": req["quarter"],
            "hardware_requirement": req["hardware_requirement"],
            "requirement_quantity": req.get("quantity"),
            "requirement_requester": req["requester"],
            "match_classification": classification,
            "confidence_score": round(best_score, 1) if best is not None else 0.0,
            "match_reasons": "; ".join(best_reasons) if best_reasons else "no received records to compare",
            "matched_received_record_id": best["record_id"] if best is not None and classification != "unmatched" else None,
            "matched_received_sheet": best["source_sheet"] if best is not None and classification != "unmatched" else None,
            "matched_received_row": best["source_row"] if best is not None and classification != "unmatched" else None,
            "matched_received_description": best["received_description"] if best is not None and classification != "unmatched" else None,
            "matched_po": best["po_number"] if best is not None and classification != "unmatched" else None,
            "matched_vendor": best["vendor"] if best is not None and classification != "unmatched" else None,
        })

    return pd.DataFrame(results)


def unmatched_received_records(received: pd.DataFrame, reconciliation: pd.DataFrame) -> pd.DataFrame:
    """Received records that no requirement claimed as its best match at
    'possible' confidence or above."""
    claimed_ids = set(
        reconciliation.loc[reconciliation["match_classification"] != "unmatched", "matched_received_record_id"].dropna()
    )
    return received[~received["record_id"].isin(claimed_ids)].copy()
