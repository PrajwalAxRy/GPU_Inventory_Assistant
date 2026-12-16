# Hardware Inventory Assistant

## Run it

```bash
cd GPU_Inventory_Assistant
export ANTHROPIC_API_KEY="your-api-key-here"   # only needed for the Chat tab
./venv/bin/streamlit run main.py
```

Open **http://localhost:8501**.

- The venv already has all dependencies installed (streamlit, pandas, openpyxl, rapidfuzz, anthropic, openai) — no `pip install` needed.
- Without an API key set, every tab still works except **Chat** (Dashboard, Reconciliation, Data Quality, and Request Guidance are pure pandas, no LLM required).
- The app reads the workbook from a fixed path set in `app/data_loader.py` (`WORKBOOK_PATH`). Update it there if the file moves.
- Stop the app with `Ctrl+C`, or free the port with `lsof -ti:8501 -sTCP:LISTEN | xargs kill`.

Chat's LLM provider is chosen in `app/config.py`, either via `INVENTORY_PROVIDER=anthropic` (default, real Claude key in `ANTHROPIC_API_KEY`, targets `api.anthropic.com`) or `INVENTORY_PROVIDER=openai` (real OpenAI key in `OPENAI_API_KEY`, targets `api.openai.com`). Point either provider at a gateway instead by setting `ANTHROPIC_BASE_URL` / `OPENAI_BASE_URL`. `LLM_GATEWAY_KEY` is still accepted as a fallback credential for either provider.

## What it is

A Streamlit app that turns `Hardware_Inventory_Consolidated.xlsx` into a searchable, groundable Hardware Inventory Assistant — five tabs:

| Tab | What it does |
|---|---|
| **Dashboard** | Filter requirement records by platform, quarter, requester, priority, status, location, PO, or keyword. Platform & quarter summary, Common Pool view, Received Status view. |
| **Reconciliation** | Matches every requirement against Received Status (description similarity + PO + quantity), classified as exact / probable / possible / unmatched — confidence is always shown, never silently upgraded. |
| **Data Quality** | Workbook-reported issues (missing quantity/requester/status, uncertain platform mapping) plus computed recommendations (generic descriptions, possible duplicates, conflicting status, unmatched cross-references) — clearly labeled fact vs. recommendation. |
| **Request Guidance** | Before raising a new hardware request, searches existing requirements, Common Pool, and Received Status for anything similar. |
| **Chat** | Natural-language Q&A over the workbook via Claude tool-use — every answer cites the worksheet and row it came from, and says "not enough evidence" rather than guessing. |

## Data rules honored

- Only `Hardware_Inventory_Consolidated.xlsx` is read — no external or synthetic data.
- **Master Timeline** is the primary requirement dataset (320 rows). Platform-specific sheets (GPK Requirements, Common Pool, etc.) are filtered views of Master Timeline and are **not** re-ingested, so nothing is double-counted.
- **Received Status** is the primary source for receipt, PO, vendor, purchase-requisition, and asset-tag evidence.
- Original status text is always preserved alongside any normalized category.
- Nothing is invented: missing quantity/status/requester/date/ownership is flagged, never guessed.

## Project layout

```
main.py              Streamlit app / UI
app/data_loader.py    Loads and normalizes the workbook into DataFrames
app/status_map.py     Free-text status -> canonical category (original text preserved)
app/reconcile.py       Requirement <-> Received-record matching + confidence classification
app/dq.py              Data-quality flags (workbook-reported + computed recommendations)
app/tools.py           Filter/search functions shared by the dashboard and the chat tool-use loop
app/chat.py            Claude tool-use loop for the Chat tab
app/riley2.css         Riley 2 design tokens + recipes, injected into the Streamlit page
```
