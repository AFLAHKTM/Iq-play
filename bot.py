import time
import random
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

def click_matching_button(page, keywords):
    """നൽകിയിട്ടുള്ള വാക്കുകളുള്ള ബട്ടണോ ലിങ്കോ കണ്ടെത്തി ക്ലിക്ക് ചെയ്യുന്നു"""
    for word in keywords:
        try:
            # ബട്ടൺ അല്ലെങ്കിൽ ക്ലിക്ക് ചെയ്യാവുന്ന ടെക്സ്റ്റ് തിരയുന്നു
            element = page.locator(f"button:has-text('{word}'), a:has-text('{word}'), [role='button']:has-text('{word}')").first
            if element.is_visible(timeout=500):
                element.click()
                print(f"Clicked: {word}")
                return True
        except:
            continue
    return False

def run_automation():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Opening {URL}...")
        page.goto(URL, timeout=60000)
        page.wait_for_load_state("networkidle")

        # 1. ലോഗിൻ ചെയ്യുന്നു
        try:
            input_box = page.locator("input[type='text'], input[type='password'], input:not([type='hidden'])").first
            if input_box.is_visible(timeout=3000):
                input_box.fill(USER_ID)
                print("Entered ID:", USER_ID)
                time.sleep(1)
                if not click_matching_button(page, ["Login", "Sign In", "Submit", "Continue", "Enter", "Go"]):
                    input_box.press("Enter")
                page.wait_for_timeout(3000)
        except Exception as e:
            print("Login step skipped or already logged in:", e)

        # 2. ഏകദേശം 5 മണിക്കൂർ തുടർച്ചയായി IQ Play കളിക്കാനുള്ള ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60  # 5 hours

        while (time.time() - start_time) < max_duration:
            try:
                # ഘട്ടം A: ഗെയിം തുടങ്ങാനോ അടുത്തതിലേക്ക് പോകാനോ ഉള്ള ബട്ടണുകൾ
                nav_buttons = [
                    "IQ Play", "Play Again", "Start Game", "Start Quiz", 
                    "Start", "Play", "Next", "Continue", "Submit", "Confirm", "Claim"
                ]
                if click_matching_button(page, nav_buttons):
                    time.sleep(2)
                    continue

                # ഘട്ടം B: ചോദ്യങ്ങൾക്കുള്ള ഓപ്ഷനുകൾ (A, B, C, D അല്ലെങ്കിൽ മറ്റ് ഓപ്ഷൻ ബട്ടണുകൾ)
                visible_buttons = page.locator("button:visible")
                btn_count = visible_buttons.count()

                if btn_count >= 2:
                    # സ്ക്രീനിൽ ഒന്നിലധികം ഓപ്ഷനുകൾ ഉണ്ടെങ്കിൽ അവയിലൊന്ന് തിരഞ്ഞെടുക്കുന്നു
                    # Logout/Menu പോലുള്ള ബട്ടണുകൾ ഒഴിവാക്കാൻ ശ്രമിക്കുന്നു
                    valid_options = []
                    for i in range(btn_count):
                        btn = visible_buttons.nth(i)
                        text = btn.inner_text().strip().lower()
                        if text not in ["logout", "exit", "back", "menu", "close", ""]:
                            valid_options.append(btn)
                    
                    if valid_options:
                        chosen = random.choice(valid_options)
                        print(f"Selected option: {chosen.inner_text().strip()}")
                        chosen.click()
                        time.sleep(2)
                        continue

                # ഒന്നും കണ്ടെത്തിയില്ലെങ്കിൽ 3 സെക്കൻഡ് കാത്തിരിക്കുന്നു (ടൈമർ ഉള്ള ഗെയിം ആണെങ്കിൽ അതിനുവേണ്ടി)
                time.sleep(3)

            except Exception as loop_error:
                print("Error in loop, reloading page...", loop_error)
                try:
                    page.reload()
                    page.wait_for_load_state("networkidle")
                except:
                    pass
                time.sleep(5)

        browser.close()

if __name__ == "__main__":
    run_automation()
