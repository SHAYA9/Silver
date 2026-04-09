"""
LinkedIn Login Setup
One-time script to create a persistent Playwright LinkedIn session.
"""
import os
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Install required package: pip install playwright")
    print("Then run: playwright install")
    raise SystemExit(1)


def main():
    session_dir = Path("./linkedin_session")
    session_dir.mkdir(parents=True, exist_ok=True)
    preferred_channel = os.getenv("PLAYWRIGHT_BROWSER_CHANNEL", "msedge")

    print("Opening LinkedIn login browser...")
    print(f"Browser channel: {preferred_channel}")
    print("1) Login to LinkedIn in the opened window")
    print("2) Wait until your feed is visible")
    print("3) Return here and press Enter to save/close")
    print("Tip: If 'Login with Google' stays blank, use LinkedIn email/password login.")

    with sync_playwright() as p:
        browser = None
        launch_errors = []
        for channel in [preferred_channel, "chrome", "msedge", None]:
            try:
                kwargs = {
                    "user_data_dir": str(session_dir),
                    "headless": False,
                    "viewport": {"width": 1280, "height": 800},
                }
                if channel:
                    kwargs["channel"] = channel
                browser = p.chromium.launch_persistent_context(**kwargs)
                break
            except Exception as e:
                launch_errors.append(f"{channel or 'chromium-default'}: {e}")

        if not browser:
            print("Failed to start LinkedIn browser session.")
            print("Make sure no other LinkedIn Playwright/orchestrator process is using ./linkedin_session")
            for err in launch_errors:
                print(f"- {err}")
            raise SystemExit(1)

        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            login_urls = [
                "https://www.linkedin.com/login",
                "https://www.linkedin.com/feed/",
            ]
            opened = False
            for url in login_urls:
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_timeout(2000)
                    if "linkedin.com" in (page.url or ""):
                        opened = True
                        break
                except Exception:
                    continue

            if not opened:
                print("LinkedIn page auto-open failed. Open manually in this tab: https://www.linkedin.com/login")

            input("Press Enter after successful login... ")
        except Exception as e:
            print(f"LinkedIn setup interrupted: {e}")
            raise SystemExit(1)
        finally:
            try:
                browser.close()
            except Exception:
                pass

    count = len(list(session_dir.glob("*")))
    print(f"LinkedIn session saved in '{session_dir}' (files: {count})")
    print("You can now run orchestrator/linkedin posting workflow.")


if __name__ == "__main__":
    main()
