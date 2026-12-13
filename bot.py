import time
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

def run_automation():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Opening {URL}...")
        page.goto(URL)
        page.wait_for_load_state("networkidle")

        # ലോഗിൻ ചെയ്യുന്നു
        try:
            input_box = page.locator("input").first
            if input_box.is_visible():
                input_box.fill(USER_ID)
                page.locator("button").first.click()
                print("Logged in with ID:", USER_ID)
                page.wait_for_timeout(3000)
        except Exception as e:
            print("Login skipped:", e)

        # ഏകദേശം 5 മണിക്കൂർ തുടർച്ചയായി പ്രവർത്തിക്കാനുള്ള ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60  # 5 hours

        while (time.time() - start_time) < max_duration:
            try:
                play_btn = page.get_by_text("IQ Play", exact=False).first
                if play_btn.is_visible():
                    play_btn.click()
                    print("Clicked IQ Play...")
                    page.wait_for_timeout(2000)

                action_btns = page.locator("button:visible")
                if action_btns.count() > 0:
                    action_btns.first.click()
                
                time.sleep(3)
            except Exception as loop_error:
                print("Retrying...", loop_error)
                time.sleep(5)

        browser.close()

if __name__ == "__main__":
    run_automation()
