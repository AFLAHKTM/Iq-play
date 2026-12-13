import time
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

def force_click_text(page, text_list):
    """പേജിൽ നൽകിയിട്ടുള്ള വാക്കുകളുള്ള ബട്ടൺ/ടെക്സ്റ്റ് സ്ക്രോൾ ചെയ്തും JavaScript വഴിയും ക്ലിക്ക് ചെയ്യുന്നു"""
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

        # 3. 60 സെക്കൻഡ് കഴിയുമ്പോഴെല്ലാം വീണ്ടും റീസ്റ്റാർട്ട് ചെയ്ത് 5 മണിക്കൂർ കളിക്കാനുള്ള ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60  # 5 hours
        memorized_indices = []
        last_status_time = 0

        while (time.time() - start_time) < max_duration:
            try:
                page_text = page.inner_text("body")

                # ഗെയിം നടക്കുന്നില്ലെങ്കിൽ (തുടക്കത്തിലോ അല്ലെങ്കിൽ 60 സെക്കൻഡ് കഴിഞ്ഞുള്ള റിസൾട്ട് പേജിലോ ആണെങ്കിൽ)
                if "MEMORIZE" not in page_text and "RECALL NOW" not in page_text:
                    # 60s കഴിഞ്ഞാൽ വരാൻ സാധ്യതയുള്ള എല്ലാ റീസ്റ്റാർട്ട് ബട്ടണുകളും പരിശോധിക്കുന്നു
                    restart_keywords = [
                        "Start 60s IQ Run", 
                        "Play Again", 
                        "Run Again", 
                        "Try Again", 
                        "Restart", 
                        "New Run", 
                        "Start"
                    ]
                    started = force_click_text(page, restart_keywords)
                    if started:
                        memorized_indices = []
                        print(f"Started / Restarted 60s IQ Run via: '{started}'", flush=True)
                        time.sleep(1.2)
                        continue

                # ഘട്ടം A: MEMORIZE
                if "MEMORIZE" in page_text:
                    lit_tiles = page.evaluate("""() => {
                        const allDivs = Array.from(document.querySelectorAll('div, button'));
                        const tiles = allDivs.filter(el => {
                            const rect = el.getBoundingClientRect();
                            return rect.width > 40 && rect.width < 160 && 
                                   Math.abs(rect.width - rect.height) < 15 &&
                                   el.children.length <= 2;
                        });
                        
                        const lit = [];
                        tiles.forEach((tile, idx) => {
                            const bg = window.getComputedStyle(tile).backgroundColor;
                            const cls = tile.className || '';
                            if (bg.includes('158, 240, 0') || bg.includes('158,240,0') || 
                                cls.includes('9EF000') || cls.includes('active') || cls.includes('lit')) {
                                lit.push(idx);
                            }
                        });
                        return { total: tiles.length, lit: lit };
                    }""")

                    if lit_tiles and len(lit_tiles['lit']) > 0:
                        if memorized_indices != lit_tiles['lit']:
                            memorized_indices = lit_tiles['lit']
                            print(f"Memorized ({len(memorized_indices)}/{lit_tiles['total']}): {memorized_indices}", flush=True)
                    
                    time.sleep(0.15)
                    continue

                # ഘട്ടം B: RECALL NOW
                if "RECALL NOW" in page_text and memorized_indices:
                    print(f"Recalling: {memorized_indices}", flush=True)
                    for idx in memorized_indices:
                        page.evaluate("""(targetIdx) => {
                            const allDivs = Array.from(document.querySelectorAll('div, button'));
                            const tiles = allDivs.filter(el => {
                                const rect = el.getBoundingClientRect();
                                return rect.width > 40 && rect.width < 160 && 
                                       Math.abs(rect.width - rect.height) < 15 &&
                                       el.children.length <= 2;
                            });
                            if (tiles[targetIdx]) {
                                tiles[targetIdx].click();
                            }
                        }""", idx)
                        time.sleep(0.08)
                    
                    memorized_indices = []
                    time.sleep(0.6)
                    continue

                # ഓരോ 15 സെക്കൻഡിലും നിലവിലെ അവസ്ഥ ലോഗിൽ കാണിക്കുന്നു
                if time.time() - last_status_time > 15:
                    short_txt = page_text[:100].replace("\n", " ")
                    print(f"Status check: {short_txt}", flush=True)
                    last_status_time = time.time()

                time.sleep(0.3)

            except Exception as e:
                print("Loop error:", e, flush=True)
                time.sleep(2)

        browser.close()

if __name__ == "__main__":
    run_automation()
