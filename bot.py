import time
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

def run_automation():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # മൊബൈൽ വ്യൂവിൽ കൃത്യമായി ബട്ടണുകൾ കാണാൻ
        context = browser.new_context(viewport={"width": 390, "height": 844})
        page = context.new_page()
        
        print(f"Opening {URL}...", flush=True)
        page.goto(URL, timeout=60000)
        page.wait_for_load_state("networkidle")

        # 1. ലോഗിൻ ചെയ്യുന്നു ('Open My Portal')
        try:
            input_box = page.locator("input").first
            if input_box.is_visible(timeout=5000):
                input_box.fill(USER_ID)
                print(f"Entered Chest No: {USER_ID}", flush=True)
                time.sleep(1)
                portal_btn = page.locator("button:has-text('Open My Portal')").first
                if portal_btn.is_visible():
                    portal_btn.click()
                    print("Clicked: Open My Portal", flush=True)
                    page.wait_for_timeout(3000)
        except Exception as e:
            print("Login step note:", e, flush=True)

        # 2. താഴെയുള്ള മെനുവിൽ 'IQ Play' ടാബ് ക്ലിക്ക് ചെയ്യുന്നു
        try:
            iq_tab = page.locator("text=IQ Play").last
            if iq_tab.is_visible(timeout=5000):
                iq_tab.click()
                print("Opened IQ Play tab", flush=True)
                page.wait_for_timeout(2000)
        except Exception as e:
            print("IQ Play tab note:", e, flush=True)

        # 3. തുടർച്ചയായി 5 മണിക്കൂർ ഗെയിം കളിക്കാനുള്ള ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60  # 5 hours
        memorized_indices = []

        while (time.time() - start_time) < max_duration:
            try:
                # 'Start 60s IQ Run' അല്ലെങ്കിൽ 'Play Again' ബട്ടൺ ഉണ്ടോ എന്ന് നോക്കുന്നു
                start_btn = page.locator("button:has-text('Start 60s IQ Run'), button:has-text('Play Again'), button:has-text('Start')").first
                if start_btn.is_visible(timeout=500):
                    start_btn.click()
                    memorized_indices = []
                    print("Started a new 60s IQ Run!", flush=True)
                    time.sleep(0.5)
                    continue

                # ഗെയിം നടക്കുന്നുണ്ടോ എന്ന് പരിശോധിക്കുന്നു ('MEMORIZE' അല്ലെങ്കിൽ 'RECALL NOW')
                page_text = page.inner_text("body")

                # ഘട്ടം A: MEMORIZE (തിളങ്ങുന്ന കള്ളികൾ കണ്ടുപിടിച്ച് ഓർത്തുവെക്കുന്നു)
                if "MEMORIZE" in page_text:
                    # ഗ്രിഡിലെ എല്ലാ കള്ളികളും പരിശോധിക്കുന്നു
                    # പച്ച നിറത്തിൽ (#9EF000 / rgb(158, 240, 0)) തിളങ്ങുന്നവ കണ്ടെത്തുന്നു
                    lit_tiles = page.evaluate("""() => {
                        const allDivs = Array.from(document.querySelectorAll('div, button'));
                        // ഗ്രിഡ് ടൈലുകൾ കണ്ടെത്താൻ
                        const tiles = allDivs.filter(el => {
                            const rect = el.getBoundingClientRect();
                            const style = window.getComputedStyle(el);
                            // ഏകദേശം സമചതുരാകൃതിയിലുള്ള ഗ്രിഡ് ബോക്സുകൾ
                            return rect.width > 40 && rect.width < 160 && 
                                   Math.abs(rect.width - rect.height) < 15 &&
                                   el.children.length <= 2;
                        });
                        
                        // ഏറ്റവും കൂടുതൽ ടൈലുകളുള്ള ഗ്രൂപ്പ് (3x3=9, 4x4=16, etc.) എടുക്കുന്നു
                        const lit = [];
                        tiles.forEach((tile, idx) => {
                            const bg = window.getComputedStyle(tile).backgroundColor;
                            const cls = tile.className || '';
                            // പച്ച നിറമോ active ക്ലാസ്സോ ഉണ്ടോ എന്ന് നോക്കുന്നു
                            if (bg.includes('158, 240, 0') || bg.includes('158,240,0') || 
                                cls.includes('9EF000') || cls.includes('active') || cls.includes('lit')) {
                                lit.push(idx);
                            }
                        });
                        return { total: tiles.length, lit: lit };
                    }""")

                    if lit_tiles and len(lit_tiles['lit']) > 0:
                        memorized_indices = lit_tiles['lit']
                        print(f"Memorized tiles ({len(memorized_indices)}): {memorized_indices}", flush=True)
                    
                    time.sleep(0.2)
                    continue

                # ഘട്ടം B: RECALL NOW (ഓർത്തുവെച്ച കള്ളികളിൽ വേഗത്തിൽ ക്ലിക്ക് ചെയ്യുന്നു)
                if "RECALL NOW" in page_text and memorized_indices:
                    print(f"Recalling tiles: {memorized_indices}", flush=True)
                    for idx in memorized_indices:
                        page.evaluate(f"""(targetIdx) => {{
                            const allDivs = Array.from(document.querySelectorAll('div, button'));
                            const tiles = allDivs.filter(el => {{
                                const rect = el.getBoundingClientRect();
                                return rect.width > 40 && rect.width < 160 && 
                                       Math.abs(rect.width - rect.height) < 15 &&
                                       el.children.length <= 2;
                            }});
                            if (tiles[targetIdx]) {{
                                tiles[targetIdx].click();
                            }}
                        }}""", idx)
                        time.sleep(0.08) # ഓരോ ക്ലിക്കിനും ഇടയിൽ ചെറിയ ഇടവേള
                    
                    memorized_indices = [] # ക്ലിക്ക് ചെയ്ത ശേഷം ലിസ്റ്റ് ക്ലിയർ ചെയ്യുന്നു
                    time.sleep(0.6)
                    continue

                time.sleep(0.3)

            except Exception as e:
                print("Loop error:", e, flush=True)
                time.sleep(2)

        browser.close()

if __name__ == "__main__":
    run_automation()
