"""Claude tool-use loop for the conversational Q&A surface. Claude never sees
the raw workbook — it can only call these grounded query tools and must cite
the sheet/row evidence returned. It is instructed to say when the workbook
doesn't provide enough evidence rather than invent an answer.
"""
from __future__ import annotations

import json

import anthropic
import pandas as pd

from . import config
from . import tools as T
from . import status_map

SYSTEM_PROMPT = """You are the Hardware Inventory Assistant for the consolidated \
workbook. You answer ONLY using the tool functions provided — they are the sole source \
of truth (Master Timeline = requirements, Received Status = receipt/PO/vendor/asset \
evidence, Data Quality = flagged records). Never invent a value, quantity, status, PO, \
vendor, asset tag, or match that a tool result doesn't contain.

Rules:
- Every factual claim must cite the worksheet name and source row(s) (e.g. "Master \
Timeline row 14") returned by a tool call.
- Distinguish required vs received vs tagged vs common-pool vs confirmed-free-for- \
allocation. Never call something "available" unless a tool result explicitly supports it.
- Do not assume a requester currently possesses hardware unless asset-tag/location/ \
handoff evidence says so.
- Reconciliation matches have confidence levels (exact/probable/possible/unmatched) — \
always state the level, never present a probable/possible match as confirmed.
- If a tool returns no rows or the question can't be answered from the workbook, say \
plainly: "The workbook does not provide enough evidence for that."
- Before recommending a brand-new hardware request, call search_similar_hardware first.
- Be concise. Use short lists/tables in markdown when returning multiple records.
"""

TOOL_DEFS = [
    {
        "name": "filter_requirements",
        "description": "Filter the Master Timeline requirement records by any combination of platform, quarter, requester, priority, status_category, location, po_number, or free-text keyword in the hardware description.",
        "input_schema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string", "description": "e.g. GPK, PNR, KRK2E, Fairview, Robotics, Audio/Porsche, Common Pool, Other/Shared"},
                "quarter": {"type": "string", "description": "e.g. Q1 2026, Q2 2026, Q3 2026, Unscheduled"},
                "requester": {"type": "string"},
                "priority": {"type": "string", "description": "e.g. P0"},
                "status_category": {"type": "string", "description": "one of: approved, tagged, ordered, awaiting_response, requires_review, not_provided"},
                "location": {"type": "string"},
                "po_number": {"type": "string"},
                "keyword": {"type": "string", "description": "free-text search in hardware requirement description"},
            },
        },
    },
    {
        "name": "filter_received",
        "description": "Filter Received Status records by po_number, purchase_requisition, vendor, status_category, keyword (received description), or asset_tag (searches the asset/current-status detail text).",
        "input_schema": {
            "type": "object",
            "properties": {
                "po_number": {"type": "string"},
                "purchase_requisition": {"type": "string"},
                "vendor": {"type": "string"},
                "status_category": {"type": "string", "description": "one of: received, unavailable, awaiting_response, yet_to_be_delivered, requires_review, tagged (evidence found in the asset detail text), handed_over (evidence found in the asset detail text)"},
                "keyword": {"type": "string"},
                "asset_tag": {"type": "string", "description": "free-text search in the asset/current-status detail column, e.g. an asset tag number or 'Whitefield'"},
            },
        },
    },
    {
        "name": "common_pool_items",
        "description": "List all Common Pool platform requirement records.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_similar_hardware",
        "description": "Search requirements, common-pool records, and received records for anything similar to a description — use this BEFORE suggesting a new hardware request should be raised. Returns a grounded recommendation.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
    {
        "name": "get_reconciliation",
        "description": "Get requirement-to-receipt reconciliation results, optionally filtered by platform, quarter, or match_classification (exact/probable/possible/unmatched).",
        "input_schema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string"},
                "quarter": {"type": "string"},
                "match_classification": {"type": "string"},
            },
        },
    },
    {
        "name": "get_data_quality",
        "description": "Get data-quality flagged records, optionally filtered by platform or issue keyword.",
        "input_schema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string"},
                "issue_keyword": {"type": "string"},
            },
        },
    },
    {
        "name": "platform_quarter_summary",
        "description": "Get requirement-line and quantity totals grouped by platform and quarter.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

# OpenAI's function-calling schema wraps the same shape differently
# (`parameters` instead of `input_schema`, nested under `function`).
OPENAI_TOOL_DEFS = [
    {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["input_schema"],
        },
    }
    for tool in TOOL_DEFS
]


def _df_to_records(df: pd.DataFrame, limit: int = 40) -> dict:
    if df is None or df.empty:
        return {"row_count": 0, "records": []}
    trimmed = df.head(limit)
    return {
        "row_count": len(df),
        "shown": len(trimmed),
        "records": json.loads(trimmed.to_json(orient="records", date_format="iso")),
    }


class InventoryChat:
    def __init__(self, inv, reconciliation: pd.DataFrame, data_quality: pd.DataFrame, api_key: str | None = None):
        self.inv = inv
        self.reconciliation = reconciliation
        self.data_quality = data_quality
        self.provider = config.LLM_PROVIDER

        if self.provider == "openai":
            import openai

            key = api_key or config.OPENAI_API_KEY
            self.model = config.OPENAI_MODEL
            self.client = openai.OpenAI(
                api_key=key, base_url=config.OPENAI_BASE_URL or None
            )
        else:
            key = api_key or config.ANTHROPIC_API_KEY
            self.model = config.ANTHROPIC_MODEL
            self.client = anthropic.Anthropic(
                api_key=key, base_url=config.ANTHROPIC_BASE_URL or None
            )

    def _dispatch(self, name: str, args: dict) -> dict:
        if name == "filter_requirements":
            df = T.filter_requirements(self.inv.requirements, **args)
        elif name == "filter_received":
            df = T.filter_received(self.inv.received, **args)
        elif name == "common_pool_items":
            df = T.common_pool_items(self.inv.requirements)
        elif name == "search_similar_hardware":
            result = T.search_similar_hardware(self.inv.requirements, self.inv.received, **args)
            return {
                "recommendation": result["recommendation"],
                "requirement_matches": _df_to_records(result["requirement_matches"]),
                "common_pool_matches": _df_to_records(result["common_pool_matches"]),
                "received_matches": _df_to_records(result["received_matches"]),
            }
        elif name == "get_reconciliation":
            df = self.reconciliation.copy()
            if args.get("platform"):
                df = df[df["platform"].str.lower() == args["platform"].lower()]
            if args.get("quarter"):
                df = df[df["quarter"].str.lower() == args["quarter"].lower()]
            if args.get("match_classification"):
                df = df[df["match_classification"] == args["match_classification"].lower()]
        elif name == "get_data_quality":
            df = self.data_quality.copy()
            if args.get("platform"):
                df = df[df["platform"].fillna("").str.lower() == args["platform"].lower()]
            if args.get("issue_keyword"):
                df = df[df["issue"].fillna("").str.lower().str.contains(args["issue_keyword"].lower())]
        elif name == "platform_quarter_summary":
            df = T.platform_quarter_summary(self.inv.requirements)
        else:
            return {"error": f"unknown tool {name}"}
        return _df_to_records(df)

    def ask(self, question: str, history: list[dict] | None = None) -> tuple[str, list[dict]]:
        messages = (history or []) + [{"role": "user", "content": question}]
        if self.provider == "openai":
            return self._ask_openai(messages)
        return self._ask_anthropic(messages)

    def _ask_anthropic(self, messages: list[dict]) -> tuple[str, list[dict]]:
        for _ in range(6):  # bounded tool-use loop
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFS,
                messages=messages,
                extra_headers={"anthropic-version": "2023-06-01"},
            )
            if resp.stop_reason != "tool_use":
                text = "".join(b.text for b in resp.content if b.type == "text")
                messages.append({"role": "assistant", "content": resp.content})
                return text, messages

            messages.append({"role": "assistant", "content": resp.content})
            tool_results = []
            for block in resp.content:
                if block.type != "tool_use":
                    continue
                result = self._dispatch(block.name, block.input or {})
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, default=str),
                })
            messages.append({"role": "user", "content": tool_results})

        return "The assistant took too many steps to resolve this question — please narrow it down.", messages

    def _ask_openai(self, messages: list[dict]) -> tuple[str, list[dict]]:
        for _ in range(6):  # bounded tool-use loop
            resp = self.client.chat.completions.create(
                model=self.model,
                max_tokens=2000,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
                tools=OPENAI_TOOL_DEFS,
            )
            msg = resp.choices[0].message
            if not msg.tool_calls:
                text = msg.content or ""
                messages.append({"role": "assistant", "content": text})
                return text, messages

            messages.append({
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [tc.model_dump() for tc in msg.tool_calls],
            })
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                result = self._dispatch(tc.function.name, args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result, default=str),
                })

        return "The assistant took too many steps to resolve this question — please narrow it down.", messages
