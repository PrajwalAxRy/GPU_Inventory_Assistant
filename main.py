import os
from pathlib import Path

import pandas as pd
import streamlit as st

from app.data_loader import load_inventory
from app import config as llm_config, status_map, tools as T, dq as DQ
from app.reconcile import reconcile, unmatched_received_records
from app.chat import InventoryChat

st.set_page_config(page_title="Hardware Inventory Assistant", layout="wide")

CSS_PATH = Path(__file__).parent / "app" / "riley2.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

PLATFORMS = ["GPK", "PNR", "KRK2E", "Fairview", "Robotics", "Audio/Porsche", "Common Pool", "Other/Shared"]


@st.cache_resource
def get_inventory():
    return load_inventory()


@st.cache_resource
def get_reconciliation(_inv):
    recon = reconcile(_inv.requirements, _inv.received)
    return recon


@st.cache_resource
def get_data_quality(_inv, _recon):
    return DQ.build_data_quality_view(_inv.requirements, _inv.received, _inv.data_quality, _recon)


inv = get_inventory()
reconciliation = get_reconciliation(inv)
data_quality = get_data_quality(inv, reconciliation)


def chip(text: str, kind: str = "") -> str:
    cls = f"r2-chip r2-chip--{kind}" if kind else "r2-chip"
    return f'<span class="{cls}">{text}</span>'


def tag(text: str, kind: str = "") -> str:
    """The asset-tag chip — this app's signature element. kind: '' (default),
    'evidence' (sheet/row citation), 'fact' (workbook-reported), or
    'recommendation' (computed, not confirmed)."""
    cls = f"r2-tag r2-tag--{kind}" if kind else "r2-tag"
    return f'<span class="{cls}">{text}</span>'


def evidence(sheet: str, row) -> str:
    return tag(f"{sheet} · row {row}", "evidence")


def readout(items: list[tuple[str, str, bool]]) -> str:
    """items: (label, value, is_first_with_live_dot)."""
    cells = []
    for label, value, live in items:
        dot = '<span class="r2-live-dot"></span>' if live else ""
        cells.append(
            f'<div class="r2-readout__item"><div class="r2-readout__label">{dot}{label}</div>'
            f'<div class="r2-readout__value">{value}</div></div>'
        )
    return f'<div class="r2-readout">{"".join(cells)}</div>'


st.markdown('<div class="r2-eyebrow">Lab Hardware Ledger</div>', unsafe_allow_html=True)
st.title("Hardware Inventory Assistant")
st.caption(
    "Ask what's required, what's arrived, and what needs attention — every answer traces back to "
    "a row in **Hardware_Inventory_Consolidated.xlsx**. Master Timeline is the requirement "
    "record, Received Status is the receipt/PO/vendor/asset-tag evidence. Platform sheets are "
    "filtered views of Master Timeline, so they're read once, not recounted."
)
st.markdown(
    readout([
        ("Workbook link", "Connected", True),
        ("Requirement lines", str(len(inv.requirements)), False),
        ("Received records", str(len(inv.received)), False),
        ("Data-quality flags", str(len(data_quality)), False),
    ]),
    unsafe_allow_html=True,
)
st.markdown('<hr class="r2-hero-rule" />', unsafe_allow_html=True)

tab_dash, tab_recon, tab_dq, tab_request, tab_chat = st.tabs(
    ["Dashboard", "Reconciliation", "Data Quality", "Request Guidance", "Chat"]
)

# ---------------------------------------------------------------- Dashboard
with tab_dash:
    st.sidebar.markdown(
        '<div class="r2-manifest-stamp">'
        '<div class="r2-manifest-stamp__title">Query Manifest</div>'
        '<div class="r2-manifest-stamp__sub">Master Timeline · 8 fields</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    f_platform = st.sidebar.selectbox("PLT · Platform", ["All"] + PLATFORMS)
    f_quarter = st.sidebar.selectbox("QTR · Quarter", ["All", "Q1 2026", "Q2 2026", "Q3 2026", "Unscheduled"])
    f_requester = st.sidebar.text_input("REQ · Requester contains")
    f_priority = st.sidebar.selectbox("PRI · Priority", ["All", "P0"])
    f_status = st.sidebar.selectbox(
        "STA · Status category",
        ["All"] + list(status_map.CANONICAL_LABELS.keys()),
        format_func=lambda k: status_map.CANONICAL_LABELS.get(k, k) if k != "All" else "All",
    )
    f_location = st.sidebar.text_input("LOC · Location contains")
    f_po = st.sidebar.text_input("PO# · PO / Order number contains")
    f_keyword = st.sidebar.text_input("KEY · Hardware description keyword")

    filtered = T.filter_requirements(
        inv.requirements,
        platform=None if f_platform == "All" else f_platform,
        quarter=None if f_quarter == "All" else f_quarter,
        requester=f_requester or None,
        priority=None if f_priority == "All" else f_priority,
        status_category=None if f_status == "All" else f_status,
        location=f_location or None,
        po_number=f_po or None,
        keyword=f_keyword or None,
    )

    st.sidebar.markdown(
        '<div class="r2-manifest-tally">'
        '<div class="r2-manifest-tally__label">Lines matched</div>'
        f'<div class="r2-manifest-tally__value">{len(filtered)}<span>/ {len(inv.requirements)}</span></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    active_filters = [
        (label, value) for label, value in [
            ("Platform", f_platform), ("Quarter", f_quarter),
            ("Requester", f_requester), ("Priority", f_priority),
            ("Status", status_map.CANONICAL_LABELS.get(f_status, f_status) if f_status != "All" else "All"),
            ("Location", f_location), ("PO", f_po), ("Keyword", f_keyword),
        ] if value and value != "All"
    ]
    if active_filters:
        tags_html = " ".join(tag(f"{label.upper()}: {value}") for label, value in active_filters)
        st.markdown(
            f'<div style="margin-bottom:14px;">{tags_html}</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"Showing {len(filtered)} of {len(inv.requirements)} requirement lines.")
    else:
        st.caption(f"No filters applied — showing all {len(inv.requirements)} requirement lines.")

    st.subheader("Platform & quarter summary")
    summary = T.platform_quarter_summary(inv.requirements)
    st.dataframe(summary, width='stretch', hide_index=True)

    st.subheader(f"Requirement records ({len(filtered)})")
    show_cols = ["record_id", "platform", "quarter", "hardware_requirement", "quantity_raw",
                 "requester", "program_use_case", "status_raw", "priority", "location",
                 "po_number", "asset_tag_details", "source_sheet", "source_row"]
    st.dataframe(filtered[show_cols], width='stretch', hide_index=True)

    st.subheader("Common Pool records")
    st.dataframe(
        T.common_pool_items(inv.requirements)[show_cols],
        width='stretch', hide_index=True,
    )

    st.subheader("Received Status records")
    recv_show = ["record_id", "po_number", "po_date", "received_description", "quantity_raw",
                 "status_raw", "current_status_asset_detail", "vendor", "purchase_requisition",
                 "source_sheet", "source_row"]
    st.dataframe(inv.received[recv_show], width='stretch', hide_index=True)

# ---------------------------------------------------------------- Reconciliation
with tab_recon:
    st.subheader("Requirement-to-Receipt Reconciliation")
    st.caption(
        "Each requirement is matched against Received Status using description similarity, "
        "PO/order number, and quantity. Confidence is always shown — a probable/possible match "
        "is never presented as confirmed."
    )
    class_filter = st.multiselect(
        "Match classification", ["exact", "probable", "possible", "unmatched"],
        default=["exact", "probable", "possible", "unmatched"],
    )
    platform_filter = st.selectbox("Platform", ["All"] + PLATFORMS, key="recon_platform")

    rdf = reconciliation[reconciliation["match_classification"].isin(class_filter)]
    if platform_filter != "All":
        rdf = rdf[rdf["platform"] == platform_filter]

    counts = reconciliation["match_classification"].value_counts()
    total = len(reconciliation) or 1
    classes = ["exact", "probable", "possible", "unmatched"]
    segs = "".join(
        f'<div class="r2-meter__seg r2-meter__seg--{c}" style="width:{counts.get(c, 0) / total * 100:.2f}%"></div>'
        for c in classes
    )
    legend = "".join(
        f'<div class="r2-meter-legend__item"><span class="r2-meter-legend__dot r2-meter-legend__dot--{c}"></span>'
        f'{c.capitalize()} — {int(counts.get(c, 0))}</div>'
        for c in classes
    )
    st.markdown(
        f'<div class="r2-meter">{segs}</div><div class="r2-meter-legend">{legend}</div>',
        unsafe_allow_html=True,
    )
    st.caption(f"{len(rdf)} of {total} requirement records shown, filtered by classification and platform above.")

    st.dataframe(rdf, width='stretch', hide_index=True)

    st.subheader("Received records with no requirement match")
    st.dataframe(unmatched_received_records(inv.received, reconciliation), width='stretch', hide_index=True)

# ---------------------------------------------------------------- Data Quality
with tab_dq:
    st.subheader("Data-Quality View")
    st.caption(
        "The solid tag is a fact reported by the workbook's own Data Quality sheet. The dashed tag "
        "is a recommendation this app computed — a possible duplicate, a description worth a second "
        "look, an unmatched record. Recommendations are never presented as confirmed."
    )
    flag_counts = data_quality["flag_type"].value_counts()
    st.markdown(
        tag(f"Workbook-reported (fact) — {int(flag_counts.get('workbook_reported', 0))}", "fact")
        + " "
        + tag(f"Computed (recommendation) — {int(flag_counts.get('computed_recommendation', 0))}", "recommendation")
        + " "
        + tag(f"Reconciliation cross-check — {int(flag_counts.get('reconciliation', 0))}", "recommendation"),
        unsafe_allow_html=True,
    )
    st.markdown("")

    issue_types = sorted(data_quality["issue"].str.extract(r"^([^(:]+)")[0].str.strip().unique())
    dq_filter = st.multiselect("Issue contains", issue_types, default=[])
    flag_type_filter = st.multiselect(
        "Flag type", sorted(data_quality["flag_type"].unique()),
        default=sorted(data_quality["flag_type"].unique()),
    )
    ddf = data_quality[data_quality["flag_type"].isin(flag_type_filter)]
    if dq_filter:
        ddf = ddf[ddf["issue"].apply(lambda i: any(t in str(i) for t in dq_filter))]

    st.caption(f"{len(ddf)} flagged records match the filters above.")
    st.dataframe(ddf, width='stretch', hide_index=True)

# ---------------------------------------------------------------- Request Guidance
with tab_request:
    st.subheader("Request Guidance")
    st.caption(
        "Describe the hardware before you raise a request. This searches Master Timeline "
        "requirements, Common Pool records, and Received Status for anything similar first."
    )
    query = st.text_input("What hardware are you about to request?", placeholder="e.g. Dediprog SF100")
    if query:
        result = T.search_similar_hardware(inv.requirements, inv.received, query)
        st.markdown(
            f'<div class="r2-guidance-card"><div class="r2-guidance-card__label">Guidance</div>'
            f'<div class="r2-guidance-card__body">{result["recommendation"]}</div></div>',
            unsafe_allow_html=True,
        )

        st.markdown("**Similar existing requirements**")
        if result["requirement_matches"].empty:
            st.write("The workbook does not provide enough evidence of a similar requirement.")
        else:
            st.dataframe(result["requirement_matches"][
                ["record_id", "platform", "quarter", "hardware_requirement", "requester",
                 "status_raw", "similarity", "source_sheet", "source_row"]
            ], width='stretch', hide_index=True)

        st.markdown("**Common Pool matches**")
        if result["common_pool_matches"].empty:
            st.write("The workbook does not provide enough evidence of a matching common-pool item.")
        else:
            st.dataframe(result["common_pool_matches"][
                ["record_id", "hardware_requirement", "quantity_raw", "requester",
                 "status_raw", "similarity", "source_sheet", "source_row"]
            ], width='stretch', hide_index=True)

        st.markdown("**Received-record matches**")
        if result["received_matches"].empty:
            st.write("The workbook does not provide enough evidence of a matching received record.")
        else:
            st.dataframe(result["received_matches"][
                ["record_id", "received_description", "quantity_raw", "status_raw", "vendor",
                 "po_number", "similarity", "source_sheet", "source_row"]
            ], width='stretch', hide_index=True)

# ---------------------------------------------------------------- Chat
with tab_chat:
    st.subheader("Ask the Inventory Assistant")
    st.caption(
        "Every answer cites the worksheet and row it came from. If the workbook doesn't say, "
        "the assistant says that instead of guessing."
    )
    api_key = llm_config.active_api_key()
    if not api_key:
        needed = "OPENAI_API_KEY" if llm_config.LLM_PROVIDER == "openai" else "ANTHROPIC_API_KEY"
        st.warning(f"Chat needs an API key. Set {needed} in this environment, then reload the page.")
    else:
        if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = []
        if "chat_display" not in st.session_state:
            st.session_state.chat_display = []

        for role, content in st.session_state.chat_display:
            with st.chat_message(role):
                st.markdown(content)

        question = st.chat_input("e.g. What hardware is required for GPK in Q2?")
        if question:
            st.session_state.chat_display.append(("user", question))
            with st.chat_message("user"):
                st.markdown(question)

            chatbot = InventoryChat(inv, reconciliation, data_quality, api_key=api_key)
            with st.chat_message("assistant"):
                with st.spinner("Checking the workbook..."):
                    answer, updated_history = chatbot.ask(question, st.session_state.chat_messages)
                st.markdown(answer)
            st.session_state.chat_messages = updated_history
            st.session_state.chat_display.append(("assistant", answer))
