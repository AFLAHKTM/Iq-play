import os
import time
from playwright.sync_api import sync_playwright

USER_ID = os.environ.get("CHEST_NO", "AA13J169")
BOT_NUM = os.environ.get("BOT_NUM", "1")
URL = "https://art-alive-member.vercel.app/"

def force_click_text(page, text_list):
    """നൽകിയിട്ടുള്ള വാക്കുകളുള്ള ബട്ടൺ/ടെക്സ്റ്റ് കണ്ടെത്തി ക്ലിക്ക് ചെയ്യുന്നു"""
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
        
        print(f"[Bot #{BOT_NUM}] Opening {URL}...", flush=True)
        page.goto(URL, timeout=60000)
        page.wait_for_load_state("networkidle")

        # 1. ലോഗിൻ ചെയ്യുന്നു
        try:
            input_box = page.locator("input").first
            if input_box.is_visible(timeout=5000):
                input_box.fill(USER_ID)
                print(f"[Bot #{BOT_NUM}] Entered Chest No", flush=True)
                time.sleep(0.8)
                clicked = force_click_text(page, ["Open My Portal"])
                if not clicked:
                    input_box.press("Enter")
                print(f"[Bot #{BOT_NUM}] Login triggered: {clicked}", flush=True)
                page.wait_for_timeout(3500)
        except Exception as e:
            print(f"[Bot #{BOT_NUM}] Login note:", e, flush=True)

        # 2. 'IQ Play' ടാബ് തുറക്കുന്നു
        iq_clicked = force_click_text(page, ["IQ Play"])
        print(f"[Bot #{BOT_NUM}] Opened tab: {iq_clicked}", flush=True)
        page.wait_for_timeout(2000)

        # 3. തുടർച്ചയായി 5 മണിക്കൂർ കളിക്കാനുള്ള ലൂപ്പ്
        start_time = time.time()
        max_duration = 5 * 60 * 60  # 5 hours
        memorized_indices = []
        round_count = 0

        while (time.time() - start_time) < max_duration:
            try:
                page_text_raw = page.inner_text("body")
                page_text = page_text_raw.upper()

                is_in_game = ("MEMORIZE" in page_text) or ("RECALL NOW" in page_text) or ("MISSED PATTERN" in page_text)

                if not is_in_game:
                    restart_keywords = ["Replay 60s", "Start 60s IQ Run", "Play Again", "Start"]
                    started = force_click_text(page, restart_keywords)
                    
                    if started:
                        round_count += 1
                        memorized_indices = []
                        print(f"[Bot #{BOT_NUM}] --- Round #{round_count} Started via '{started}' ---", flush=True)
                        time.sleep(0.8)
                        continue
                    else:
                        force_click_text(page, ["IQ Play"])
                        time.sleep(1)
                        continue

                # ഘട്ടം A: MEMORIZE
                if "MEMORIZE" in page_text:
                    lit_data = page.evaluate("""() => {
                        const allDivs = Array.from(document.querySelectorAll('div, button'));
                        const tiles = allDivs.filter(el => {
                            const rect = el.getBoundingClientRect();
                            return rect.width >= 35 && rect.width <= 130 && 
                                   Math.abs(rect.width - rect.height) < 10 &&
                                   rect.top >= 220 && rect.bottom <= 740 &&
                                   el.children.length <= 1;
                        });

                        const lit = [];
                        tiles.forEach((tile, idx) => {
                            const st = window.getComputedStyle(tile);
                            const bg = st.backgroundColor;
                            const cls = (tile.className || '').toString().toLowerCase();
                            
                            const rgbMatch = bg.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
                            let isBrightGreen = false;
                            if (rgbMatch) {
                                const r = parseInt(rgbMatch[1]);
                                const g = parseInt(rgbMatch[2]);
                                if (g > 180 && r > 100) isBrightGreen = true;
                            }

                            if (isBrightGreen || cls.includes('9ef000') || st.boxShadow.includes('158, 240, 0')) {
                                lit.push(idx);
                            }
                        });
                        return { total: tiles.length, lit: lit };
                    }""")

                    if lit_data and len(lit_data['lit']) > 0:
                        if memorized_indices != lit_data['lit']:
                            memorized_indices = lit_data['lit']
                            print(f"[Bot #{BOT_NUM}] Memorized ({len(memorized_indices)}/{lit_data['total']}): {memorized_indices}", flush=True)
                    
                    time.sleep(0.1)
                    continue

                # ഘട്ടം B: RECALL NOW
                if "RECALL NOW" in page_text and memorized_indices:
                    print(f"[Bot #{BOT_NUM}] Recalling {len(memorized_indices)} tiles...", flush=True)
                    page.evaluate("""(indices) => {
                        const allDivs = Array.from(document.querySelectorAll('div, button'));
                        const tiles = allDivs.filter(el => {
                            const rect = el.getBoundingClientRect();
                            return rect.width >= 35 && rect.width <= 130 && 
                                   Math.abs(rect.width - rect.height) < 10 &&
                                   rect.top >= 220 && rect.bottom <= 740 &&
                                   el.children.length <= 1;
                        });
                        for (const idx of indices) {
                            if (tiles[idx]) {
                                tiles[idx].click();
                            }
                        }
                    }""", memorized_indices)
                    
                    memorized_indices = []
                    time.sleep(0.45)
                    continue

                time.sleep(0.15)

            except Exception as e:
                print(f"[Bot #{BOT_NUM}] Loop error:", e, flush=True)
                time.sleep(1.5)

        browser.close()

if __name__ == "__main__":
    run_automation()
