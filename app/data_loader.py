"""Loads Hardware_Inventory_Consolidated.xlsx into normalized, traceable DataFrames.

Rules honored:
- Master Timeline is the primary requirement dataset (320 rows).
- Platform-specific sheets (GPK Requirements, Common Pool, etc.) are filtered
  views of Master Timeline and are NOT re-ingested, to avoid double counting.
- Received Status is the primary receipt/PO/vendor/asset-tag evidence source.
- Data Quality sheet issues are loaded verbatim and cross-referenced.
- Every row keeps its source sheet name + 1-based source row number for
  drill-down/traceability.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import openpyxl
import pandas as pd

WORKBOOK_PATH = "data/Hardware_Inventory_Consolidated.xlsx"

MT_COLUMNS = [
    "platform", "quarter", "timeline_need_by", "hardware_requirement", "category",
    "quantity_raw", "requester", "program_use_case", "status_raw", "priority",
    "location", "po_number", "asset_tag_details", "remarks", "reference_link",
    "source_workbook_sheet",
]

RS_COLUMNS = [
    "po_number", "po_date", "received_description", "quantity_raw", "status_raw",
    "current_status_asset_detail", "vendor", "purchase_requisition",
]

DQ_COLUMNS = ["issue", "platform", "quarter", "hardware_requirement", "requester", "source"]


def _sheet_to_rows(ws):
    rows = list(ws.iter_rows(values_only=True))
    return rows[0], rows[1:]


@dataclass
class Inventory:
    requirements: pd.DataFrame
    received: pd.DataFrame
    data_quality: pd.DataFrame
    platform_summary: pd.DataFrame
    executive_summary: pd.DataFrame


def _numeric_quantity(raw):
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    m = re.search(r"-?\d+(\.\d+)?", str(raw))
    return float(m.group()) if m else None


def load_inventory(path: str = WORKBOOK_PATH) -> Inventory:
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)

    _, mt_rows = _sheet_to_rows(wb["Master Timeline"])
    req = pd.DataFrame(mt_rows, columns=MT_COLUMNS)
    req.insert(0, "record_id", [f"MT-{i+2}" for i in range(len(req))])
    req.insert(1, "source_sheet", "Master Timeline")
    req.insert(2, "source_row", range(2, len(req) + 2))
    req["quantity"] = req["quantity_raw"].apply(_numeric_quantity)
    req["quantity_is_numeric"] = req["quantity_raw"].apply(
        lambda v: v is None or isinstance(v, (int, float))
    )

    _, rs_rows = _sheet_to_rows(wb["Received Status"])
    recv = pd.DataFrame(rs_rows, columns=RS_COLUMNS)
    recv.insert(0, "record_id", [f"RS-{i+2}" for i in range(len(recv))])
    recv.insert(1, "source_sheet", "Received Status")
    recv.insert(2, "source_row", range(2, len(recv) + 2))
    recv["quantity"] = recv["quantity_raw"].apply(_numeric_quantity)

    _, dq_rows = _sheet_to_rows(wb["Data Quality"])
    dq = pd.DataFrame(dq_rows, columns=DQ_COLUMNS)
    dq.insert(0, "source_sheet", "Data Quality")
    dq.insert(1, "source_row", range(2, len(dq) + 2))

    _, ps_rows = _sheet_to_rows(wb["Platform Summary"])
    ps = pd.DataFrame(ps_rows, columns=[
        "platform", "quarter", "requirement_lines", "total_qty_numeric", "assignees", "status_snapshot",
    ])

    _, es_rows = _sheet_to_rows(wb["Executive Summary"])
    es = pd.DataFrame(es_rows, columns=["metric", "value"])

    wb.close()
    return Inventory(req, recv, dq, ps, es)
