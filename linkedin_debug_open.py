"""
LinkedIn Debug Open
Opens persistent LinkedIn session and keeps browser open until Ctrl+C.
"""
import time
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            "./linkedin_session",
            headless=False,
            viewport={"width": 1280, "height": 800},
            channel="msedge",
        )
        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
        print("LinkedIn opened. Keep this terminal running.")
        print("Press Ctrl+C to close browser.")
        try:
            while True:
                time.sleep(2)
        except KeyboardInterrupt:
            pass
        browser.close()


if __name__ == "__main__":
    main()
