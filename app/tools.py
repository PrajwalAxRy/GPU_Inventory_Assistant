"""Query/filter/search functions over the loaded inventory. These are the same
functions used by the dashboard filters and exposed to Claude as tool-use
functions for the chat assistant — one source of truth for both surfaces.
"""
from __future__ import annotations

import pandas as pd
from rapidfuzz import fuzz

from . import status_map


def filter_requirements(
    requirements: pd.DataFrame,
    platform: str | None = None,
    quarter: str | None = None,
    requester: str | None = None,
    priority: str | None = None,
    status_category: str | None = None,
    location: str | None = None,
    po_number: str | None = None,
    keyword: str | None = None,
) -> pd.DataFrame:
    df = requirements.copy()
    df["status_category"] = df["status_raw"].apply(status_map.normalize_requirement_status)
    df["is_unscheduled"] = df["quarter"].apply(status_map.is_unscheduled)

    if platform:
        df = df[df["platform"].str.lower() == platform.lower()]
    if quarter:
        df = df[df["quarter"].str.lower() == quarter.lower()]
    if requester:
        df = df[df["requester"].fillna("").str.lower().str.contains(requester.lower())]
    if priority:
        df = df[df["priority"].fillna("").str.lower() == priority.lower()]
    if status_category:
        df = df[df["status_category"] == status_category.lower().replace(" ", "_")]
    if location:
        df = df[df["location"].fillna("").str.lower().str.contains(location.lower())]
    if po_number:
        df = df[df["po_number"].fillna("").astype(str).str.contains(str(po_number))]
    if keyword:
        df = df[df["hardware_requirement"].fillna("").str.lower().str.contains(keyword.lower())]
    return df


def filter_received(
    received: pd.DataFrame,
    po_number: str | None = None,
    purchase_requisition: str | None = None,
    vendor: str | None = None,
    status_category: str | None = None,
    keyword: str | None = None,
    asset_tag: str | None = None,
) -> pd.DataFrame:
    df = received.copy()
    df["status_category"] = df["status_raw"].apply(status_map.normalize_received_status)
    evidence_flags = df["current_status_asset_detail"].apply(status_map.asset_evidence_flags)
    df["is_tagged"] = evidence_flags.apply(lambda f: f["tagged"])
    df["is_handed_over"] = evidence_flags.apply(lambda f: f["handed_over"])
    df["received_location"] = evidence_flags.apply(lambda f: f["received_location"])

    if po_number:
        df = df[df["po_number"].fillna("").astype(str).str.contains(str(po_number))]
    if purchase_requisition:
        df = df[df["purchase_requisition"].fillna("").astype(str).str.contains(str(purchase_requisition))]
    if vendor:
        df = df[df["vendor"].fillna("").str.lower().str.contains(vendor.lower())]
    if status_category:
        s = status_category.lower().replace(" ", "_")
        if s == "tagged":
            df = df[df["is_tagged"]]
        elif s == "handed_over":
            df = df[df["is_handed_over"]]
        else:
            df = df[df["status_category"] == s]
    if keyword:
        df = df[df["received_description"].fillna("").str.lower().str.contains(keyword.lower())]
    if asset_tag:
        df = df[df["current_status_asset_detail"].fillna("").str.lower().str.contains(asset_tag.lower())]
    return df


def common_pool_items(requirements: pd.DataFrame) -> pd.DataFrame:
    return requirements[requirements["platform"] == "Common Pool"].copy()


def search_similar_hardware(requirements: pd.DataFrame, received: pd.DataFrame,
                             query: str, threshold: int = 60) -> dict:
    """Used by request guidance: before recommending a new request, search
    existing requirement records, common-pool records, and received records
    for anything similar. Returns grounded evidence, never a guess."""
    def score_col(df, col):
        scored = df.copy()
        scored["similarity"] = scored[col].fillna("").apply(
            lambda v: fuzz.token_set_ratio(query.lower(), str(v).lower())
        )
        return scored[scored["similarity"] >= threshold].sort_values("similarity", ascending=False)

    req_matches = score_col(requirements, "hardware_requirement")
    common_pool_matches = req_matches[req_matches["platform"] == "Common Pool"]
    received_matches = score_col(received, "received_description")

    return {
        "requirement_matches": req_matches,
        "common_pool_matches": common_pool_matches,
        "received_matches": received_matches,
        "recommendation": _guidance_text(req_matches, common_pool_matches, received_matches),
    }


def _guidance_text(req_matches, common_pool_matches, received_matches) -> str:
    if not common_pool_matches.empty:
        return ("Similar item(s) already exist in the Common Pool — check availability there "
                "before raising a new request.")
    if not received_matches.empty:
        best = received_matches.iloc[0]
        if status_map.normalize_received_status(best["status_raw"]) == "received":
            return (f"A similar item was already received (PO {best['po_number']}, "
                     f"'{best['received_description']}') — verify it isn't already allocatable "
                     f"before raising a new request.")
    if not req_matches.empty:
        return ("Similar requirement(s) already exist in the Master Timeline — check their status "
                "before raising a duplicate request.")
    return ("The workbook does not provide enough evidence of a similar existing requirement, "
            "common-pool item, or received record — a new request appears reasonable, but this "
            "is a recommendation, not a guarantee of non-duplication.")


def platform_quarter_summary(requirements: pd.DataFrame) -> pd.DataFrame:
    df = requirements.copy()
    df["status_category"] = df["status_raw"].apply(status_map.normalize_requirement_status)
    agg = df.groupby(["platform", "quarter"]).agg(
        requirement_lines=("record_id", "count"),
        total_quantity=("quantity", "sum"),
        distinct_requesters=("requester", lambda s: s.dropna().nunique()),
    ).reset_index()
    return agg
