from playwright.sync_api import sync_playwright
import pandas as pd
import os


def save_to_csv(input_address: dict):
    df = pd.DataFrame(input_address, index=[0])
    if os.path.exists("outputs.csv"):
        df.to_csv("outputs.csv", index=False, mode="a", header=None)
    else:
        df.to_csv("outputs.csv", index=False)


def is_already_scraped(address: str) -> bool:
    if os.path.exists("output.csv"):
        return False
    df = pd.read_csv("output.csv")
    if address in df["original_address"]:
        return True
    else:
        return False


def save_index(index_number: int) -> None:
    with open("progress.txt", "w") as f:
        f.write(f"{index_number}")


def get_index() -> int:
    try:
        with open("progress.txt", "r") as f:
            return int(f.read())
    except Exception as _:
        return 0


def load_page():
    df = pd.read_csv("input.csv")
    current_idx = get_index()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.google.com/maps", timeout=30000)
        print(page.title())
        is_new = True
        for idx, row in df[current_idx:].iterrows():
            address = row["D. FULL_ADDRESS"]
            print(f"Address - {address} | {idx}")
            try:
                page.locator('input[id="searchboxinput"]').first.fill(address)
            except Exception as _:
                page.locator('input[class="searchboxinput"]').first.fill(address)
            page.locator('button[id="searchbox-searchbutton"]').click()
            if is_new:
                page.wait_for_timeout(5000)
            else:
                page.wait_for_timeout(5000)
            full_address_node = page.locator(
                """div[data-tooltip="Copier l'adresse"]"""
            ).first
            if full_address_node.is_visible(timeout=5000):
                full_address = full_address_node.text_content()
                print(f"Address | Without ZIP: {address} | With ZIP: {full_address}")
                save_to_csv(
                    {"original_address": address, "scraped_address": full_address}
                )
            save_index(idx + 1)
            is_new = False
        browser.close()


if __name__ == "__main__":
    addresses = [
        "VIA DELLA SELVA PESCAROLA 42/7, BOLOGNA BO, Italia",
        "VIA ARTURO SOLARI 9 Interno 7, BOLOGNA BO, Italia",
    ]
    load_page(addresses)
