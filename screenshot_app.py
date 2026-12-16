import time
from playwright.sync_api import sync_playwright

URL = "http://localhost:8501"
OUT = "screenshots"

def shot(page, name):
    path = f"{OUT}/{name}.png"
    page.screenshot(path=path, full_page=True)
    print("saved", path)

def click_tab(page, name):
    page.get_by_role("tab", name=name).click()
    time.sleep(1.5)

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1600, "height": 1000})
    page.goto(URL)
    page.wait_for_selector("text=Hardware Inventory Assistant", timeout=30000)
    time.sleep(2)

    # 1. Dashboard
    shot(page, "01_dashboard")

    # 2. Reconciliation
    click_tab(page, "Reconciliation")
    shot(page, "02_reconciliation")

    # 3. Data Quality
    click_tab(page, "Data Quality")
    shot(page, "03_data_quality")

    # 4. Request Guidance
    click_tab(page, "Request Guidance")
    time.sleep(1)
    inp = page.get_by_placeholder("e.g. Dediprog SF100")
    inp.click()
    inp.fill("Dediprog SF100")
    page.keyboard.press("Enter")
    time.sleep(2)
    shot(page, "04_request_guidance")

    # 5-7. Chat with 3 different queries
    click_tab(page, "Chat")
    time.sleep(1)

    queries = [
        "What hardware is required for GPK in Q2?",
        "What is the data quality status of the Master Timeline sheet?",
        "Which received records are unmatched to any requirement?",
    ]
    for i, q in enumerate(queries, start=5):
        chat_input = page.get_by_placeholder("e.g. What hardware is required for GPK in Q2?")
        chat_input.click()
        chat_input.fill(q)
        page.keyboard.press("Enter")
        # wait for spinner to disappear / answer to render
        page.wait_for_selector("text=Checking the workbook...", timeout=10000)
        page.wait_for_selector("text=Checking the workbook...", state="detached", timeout=60000)
        time.sleep(1.5)
        shot(page, f"0{i}_chat_query_{i-4}")

    browser.close()
