import time
from playwright.sync_api import sync_playwright

USER_ID = "AA13J169"
URL = "https://art-alive-member.vercel.app/"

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
                input_box.click()
                input_box.fill(USER_ID)
                print(f"Entered Chest No: {USER_ID}", flush=True)
                time.sleep(1)
                
                # Enter കീ അമർത്തുന്നു
                input_box.press("Enter")
                time.sleep(1)
                
                # 'Open My Portal' എന്ന വാക്കുള്ള ഏത് എലമെന്റും കണ്ടെത്തി ക്ലിക്ക് ചെയ്യുന്നു
                portal_btn = page.get_by_text("Open My Portal", exact=False).first
                if portal_btn.is_visible(timeout=2000):
                    portal_btn.click(force=True)
                    print("Clicked: Open My Portal", flush=True)
                
                page.wait_for_timeout(4000)
        except Exception as e:
            print("Login step note:", e, flush=True)

        # ലോഗിൻ വിജയിച്ചോ എന്ന് പരിശോധിക്കുന്നു
        print("Current screen text preview:", page.inner_text("body")[:150].replace("\n", " "), flush=True)

        # 2. താഴെയുള്ള മെനുവിൽ 'IQ Play' ടാബ് ക്ലിക്ക് ചെയ്യുന്നു
        try:
            iq_tab = page.get_by_text("IQ Play", exact=False).last
            if iq_tab.is_visible(timeout=5000):
                iq_tab.click(force=True)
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
                # 'Start 60s IQ Run' അല്ലെങ്കിൽ 'Play Again' ബട്ടൺ ക്ലിക്ക് ചെയ്യുന്നു
                start_btn = page.get_by_text("Start 60s IQ Run", exact=False).first
                if not start_btn.is_visible():
                    start_btn = page.get_by_text("Play Again", exact=False).first

                if start_btn.is_visible(timeout=500):
                    start_btn.click(force=True)
                    memorized_indices = []
                    print("Started a new 60s IQ Run!", flush=True)
                    time.sleep(0.5)
                    continue

                page_text = page.inner_text("body")

                # ഘട്ടം A: MEMORIZE (തിളങ്ങുന്ന കള്ളികൾ ഓർത്തുവെക്കുന്നു)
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
                        memorized_indices = lit_tiles['lit']
                        print(f"Memorized tiles ({len(memorized_indices)}): {memorized_indices}", flush=True)
                    
                    time.sleep(0.2)
                    continue

                # ഘട്ടം B: RECALL NOW (ഓർത്തുവെച്ച കള്ളികളിൽ ക്ലിക്ക് ചെയ്യുന്നു)
                if "RECALL NOW" in page_text and memorized_indices:
                    print(f"Recalling tiles: {memorized_indices}", flush=True)
                    for idx in memorized_indices:
                        page.evaluate(f"""(targetIdx) => {{
                            const allDivs = Array.from(document.querySelectorAll('div, button'));
                            const tiles = allDivs.filter(el => {{
                                const rect = el.getBoundingClientRect();
                                return rect.width > 40 && rect.width < 160
