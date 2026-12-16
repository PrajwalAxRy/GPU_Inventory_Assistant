import time
from playwright.sync_api import sync_playwright

URL = "http://localhost:8501"
OUT = "screenshots"


def shot(page, name):
    path = f"{OUT}/{name}.png"
    page.screenshot(path=path, full_page=True)
    print("saved", path)


def wait_for_answer(page, prev_count):
    # wait until a new chat message bubble appears and stays stable
    deadline = time.time() + 90
    while time.time() < deadline:
        count = page.locator("[data-testid='stChatMessage']").count()
        if count > prev_count:
            # wait for spinner (if any) to clear
            if page.locator("text=Checking the workbook...").count() == 0:
                time.sleep(1.5)
                return
        time.sleep(1)
    raise TimeoutError("answer never arrived")


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1600, "height": 1000})
    page.goto(URL)
    page.wait_for_selector("text=Hardware Inventory Assistant", timeout=30000)
    time.sleep(2)

    page.get_by_role("tab", name="Chat").click()
    time.sleep(1.5)

    queries = [
        "What hardware is required for GPK in Q2?",
        "What is the data quality status of the Master Timeline sheet?",
        "Which received records are unmatched to any requirement?",
    ]
    for i, q in enumerate(queries, start=5):
        prev_count = page.locator("[data-testid='stChatMessage']").count()
        chat_input = page.get_by_placeholder("e.g. What hardware is required for GPK in Q2?")
        chat_input.wait_for(state="visible", timeout=15000)
        chat_input.click()
        chat_input.fill(q)
        page.keyboard.press("Enter")
        time.sleep(1.0)
        wait_for_answer(page, prev_count)
        shot(page, f"0{i}_chat_query_{i-4}")

    browser.close()
