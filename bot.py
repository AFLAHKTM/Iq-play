import time
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

def force_click_text(page, text_list):
    return page.evaluate("""(texts) => {
        const elements = Array.from(document.querySelectorAll('button, a, div[role="button"], span'));
        for (const t of texts) {
            const target = elements.find(el => {
                const txt = (el.innerText || '').trim();
                return txt.toLowerCase().includes(t.toLowerCase()) && el.offsetParent !== null;
            });
            if (target) {
                target.scrollIntoView({ behavior: 'instant', block: 'center' });
                target.click();
                return target.innerText.trim();
            }
        }
        return null;
    }""", text_list)

def run_automation():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 390, "height": 844})
        page = context.new_page()
        
        print(f"Opening {URL}...", flush=True)
        page.goto(URL, timeout=60000)
        page.wait_for_load_state("networkidle")

        # 1. ലോഗിൻ ചെയ്യുന്നു
        try:
            input_box = page.locator("input").first
            if input_box.is_visible(timeout=5000):
                input_box.fill(USER_ID)
                print(f"Entered Chest No: {USER_ID}", flush=True)
                time.sleep(1)
                clicked = force_click_text(page, ["Open My Portal"])
                if not clicked:
                    input_box.press("Enter")
                print(f"Login action triggered: {clicked}", flush=True)
                page.wait_for_timeout(4000)
        except Exception as e:
            print("Login step note:", e, flush=True)

        # 2. 'IQ Play' ടാബ് തുറക്കുന്നു
        iq_clicked = force_click_text(page, ["IQ Play"])
        print(f"Clicked tab: {iq_clicked}", flush=True)
        page.wait_for_timeout(2500)

        # 3. ഗെയിം ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60
        memorized_indices = []
        last_status_time = 0

        while (time.time() - start_time) < max_duration:
            try:
                page_text_raw = page.inner_text("body")
                page_text = page_text_raw.upper()

                # ഗെയിം സ്ക്രീനിൽ അല്ലെങ്കിൽ (MEMORIZE / RECALL / SCORE / STREAK ഇല്ലെങ്കിൽ)
                is_in_game = ("MEMORIZE" in page_text) or ("RECALL" in page_text) or ("STREAK" in page_text and "LVL" in page_text)

                if not is_in_game:
                    if "START 60S IQ RUN" not in page_text and "PLAY AGAIN" not in page_text:
                        force_click_text(page, ["IQ Play"])
                        time.sleep(1)
                        page_text_raw = page.inner_text("body")
                        page_text = page_text_raw.upper()

                    restart_keywords = [
                        "Start 60s IQ Run", "Play Again", "Run Again", 
                        "Try Again", "Restart", "New Run", "Start"
                    ]
                    started = force_click_text(page, restart_keywords)
                    if started:
                        memorized_indices = []
                        print(f"Started / Restarted 60s IQ Run via: '{started}'", flush=True)
                        time.sleep(1.0)
                        continue

                # ഘട്ടം A: MEMORIZE (തിളങ്ങുന്ന കള്ളികൾ കണ്ടുപിടിച്ച് ഓർത്തുവെക്കുന്നു)
                if "MEMORIZE" in page_text or "LOCK THE NEON" in page_text:
                    grid_info = page.evaluate("""() => {
                        const allEls = Array.from(document.querySelectorAll('div, button'));
                        const candidates = allEls.filter(el => {
                            const rect = el.getBoundingClientRect();
                            return rect.width >= 30 && rect.width <= 180 && 
                                   Math.abs(rect.width - rect.height) < 20 &&
                                   rect.top > 150 && rect.bottom < 780 &&
                                   el.children.length <= 2;
                        });
                        
                        return candidates.map((el, i) => {
                            const st = window.getComputedStyle(el);
                            return {
                                idx: i,
                                bg: st.backgroundColor,
                                shadow: st.boxShadow !== 'none' ? 'yes' : 'no',
                                cls: (el.className || '').toString().slice(0, 40)
                            };
                        });
                    }""")

                    if grid_info:
                        lit = [d['idx'] for d in grid_info if '158, 240, 0' in d['bg'] or '158,240,0' in d['bg'] or d['shadow'] == 'yes' or '9ef000' in d['cls'].lower()]
                        if lit and memorized_indices != lit:
                            memorized_indices = lit
                            print(f"Memorized ({len(lit)}/{len(grid_info)}): {lit}", flush=True)
                        elif not lit and time.time() - last_status_time > 4:
                            print(f"DEBUG Grid ({len(grid_info)} tiles): {grid_info[:3]}", flush=True)
                            last_status_time = time.time()
                    
                    time.sleep(0.15)
                    continue

                # ഘട്ടം B: RECALL NOW (ഓർത്തുവെച്ച കള്ളികളിൽ ക്ലിക്ക് ചെയ്യുന്നു)
                if ("RECALL" in page_text or "TAP ALL" in page_text) and memorized_indices:
                    print(f"Recalling: {memorized_indices}", flush=True)
                    for idx in memorized_indices:
                        page.evaluate("""(targetIdx) => {
                            const allEls = Array.from(document.querySelectorAll('div, button'));
                            const candidates = allEls.filter(el => {
                                const rect = el.getBoundingClientRect();
                                return rect.width >= 30 && rect.width <= 180 && 
                                       Math.abs(rect.width - rect.height) < 20 &&
                                       rect.top > 150 && rect.bottom < 780 &&
                                       el.children.length <= 2;
                            });
                            if (candidates[targetIdx]) {
                                candidates[targetIdx].click();
                            }
                        }""", idx)
                        time.sleep(0.08)
                    
                    memorized_indices = []
                    time.sleep(0.6)
                    continue

                # ഗെയിമിൽ ആയിരുന്നിട്ടും മറ്റൊന്നും നടന്നില്ലെങ്കിൽ സ്ക്രീനിലെ വാക്ക് ലോഗിൽ കാണിക്കുന്നു
                if time.time() - last_status_time > 5:
                    short_txt = page_text_raw[:100].replace("\n", " ")
                    print(f"In-game status: {short_txt}", flush=True)
                    last_status_time = time.time()

                time.sleep(0.2)

            except Exception as e:
                print("Loop error:", e, flush=True)
                time.sleep(2)

        browser.close()

if __name__ == "__main__":
    run_automation()
