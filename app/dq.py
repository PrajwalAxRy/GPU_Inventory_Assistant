"""Data-quality intelligence: combines the workbook's own Data Quality sheet
(authoritative) with additional computed checks the workbook doesn't already
flag. Every computed flag is a recommendation, not a fact, and says so.
"""
from __future__ import annotations

import pandas as pd
from rapidfuzz import fuzz

from . import status_map

GENERIC_MARKERS = ("@", "share details", "tbd", "n/a")


def sheet_data_quality(dq_df: pd.DataFrame) -> pd.DataFrame:
    out = dq_df.copy()
    out["flag_type"] = "workbook_reported"
    out["confidence"] = "confirmed"
    return out


def generic_descriptions(requirements: pd.DataFrame) -> pd.DataFrame:
    def is_generic(desc):
        if desc is None:
            return True
        d = str(desc).strip().lower()
        if len(d) < 4:
            return True
        return any(m in d for m in GENERIC_MARKERS)

    mask = requirements["hardware_requirement"].apply(is_generic)
    rows = requirements[mask].copy()
    rows["issue"] = "Missing or generic hardware description"
    rows["flag_type"] = "computed_recommendation"
    rows["confidence"] = "recommendation"
    return rows[["issue", "platform", "quarter", "hardware_requirement", "requester",
                 "source_sheet", "source_row", "flag_type", "confidence"]]


def possible_duplicates(requirements: pd.DataFrame, threshold: int = 85) -> pd.DataFrame:
    """Same platform+quarter, similar description text, different rows.
    Flagged as a recommendation to review — not asserted as a confirmed dup."""
    rows = []
    grouped = requirements.groupby(["platform", "quarter"])
    for (_platform, _quarter), group in grouped:
        recs = group.to_dict("records")
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                a, b = recs[i], recs[j]
                da, db = a["hardware_requirement"], b["hardware_requirement"]
                if not da or not db:
                    continue
                score = fuzz.token_set_ratio(str(da), str(db))
                if score >= threshold:
                    rows.append({
                        "issue": f"Possible duplicate requirement (similarity {score:.0f}%) with {b['record_id']}",
                        "platform": a["platform"], "quarter": a["quarter"],
                        "hardware_requirement": a["hardware_requirement"],
                        "requester": a["requester"],
                        "source_sheet": a["source_sheet"], "source_row": a["source_row"],
                        "flag_type": "computed_recommendation", "confidence": "recommendation",
                    })
    return pd.DataFrame(rows)


def conflicting_status(requirements: pd.DataFrame, received: pd.DataFrame) -> pd.DataFrame:
    """Requirement marked as an advanced status (Tagged/Approved) in Master
    Timeline for a PO number that Received Status marks as unavailable/no
    stock for the same PO — a genuine contradiction worth a human look."""
    rows = []
    recv_status_by_po = {}
    for _, r in received.iterrows():
        po = str(r.get("po_number") or "").strip()
        if po:
            recv_status_by_po.setdefault(po, []).append(status_map.normalize_received_status(r["status_raw"]))

    for _, req in requirements.iterrows():
        po = str(req.get("po_number") or "").strip()
        if not po or po not in recv_status_by_po:
            continue
        req_norm = status_map.normalize_requirement_status(req["status_raw"])
        recv_norms = recv_status_by_po[po]
        if req_norm in ("tagged", "approved", "ordered") and "unavailable" in recv_norms:
            rows.append({
                "issue": f"Conflicting status: requirement says '{req['status_raw']}' but Received Status "
                         f"for PO {po} shows unavailable/no stock",
                "platform": req["platform"], "quarter": req["quarter"],
                "hardware_requirement": req["hardware_requirement"],
                "requester": req["requester"],
                "source_sheet": req["source_sheet"], "source_row": req["source_row"],
                "flag_type": "computed_recommendation", "confidence": "recommendation",
            })
    return pd.DataFrame(rows)


def unmatched_from_reconciliation(reconciliation: pd.DataFrame, received: pd.DataFrame) -> pd.DataFrame:
    from .reconcile import unmatched_received_records

    unmatched_reqs = reconciliation[reconciliation["match_classification"] == "unmatched"].copy()
    unmatched_reqs["issue"] = "Requirement without a received match"
    unmatched_reqs["flag_type"] = "reconciliation"
    unmatched_reqs["confidence"] = "recommendation"
    unmatched_reqs = unmatched_reqs.rename(columns={
        "requirement_sheet": "source_sheet", "requirement_row": "source_row",
        "requirement_requester": "requester",
    })
    a = unmatched_reqs[["issue", "platform", "quarter", "hardware_requirement", "requester",
                         "source_sheet", "source_row", "flag_type", "confidence"]]

    unrecv = unmatched_received_records(received, reconciliation).copy()
    unrecv["issue"] = "Received record without a requirement match"
    unrecv["platform"] = None
    unrecv["quarter"] = None
    unrecv["hardware_requirement"] = unrecv["received_description"]
    unrecv["requester"] = None
    unrecv["flag_type"] = "reconciliation"
    unrecv["confidence"] = "recommendation"
    b = unrecv[["issue", "platform", "quarter", "hardware_requirement", "requester",
                "source_sheet", "source_row", "flag_type", "confidence"]]

    return pd.concat([a, b], ignore_index=True)


def build_data_quality_view(requirements: pd.DataFrame, received: pd.DataFrame,
                             dq_sheet: pd.DataFrame, reconciliation: pd.DataFrame) -> pd.DataFrame:
    parts = [
        sheet_data_quality(dq_sheet),
        generic_descriptions(requirements),
        possible_duplicates(requirements),
        conflicting_status(requirements, received),
        unmatched_from_reconciliation(reconciliation, received),
    ]
    cols = ["issue", "platform", "quarter", "hardware_requirement", "requester",
            "source_sheet", "source_row", "flag_type", "confidence"]
    parts = [p[cols] for p in parts if not p.empty]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=cols)
