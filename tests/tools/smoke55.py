from paths import ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8956','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8956)
U='http://localhost:8956/'; SH=shots('55')
import os; os.makedirs(SH, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':412,'height':915}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        await pg.goto(U+'#/diet/products'); await pg.wait_for_timeout(200); await pg.screenshot(path=SH+'1-empty.png')
        await pg.click('[data-a=padd]'); await pg.fill('#pf-name','Baton zbożowy'); await pg.fill('#pf-kcal','395'); await pg.fill('#pf-piece','24'); await pg.fill('#pf-ean','5900000000011')
        await pg.screenshot(path=SH+'2-form.png'); await pg.click('[data-a=pfsave]'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=SH+'3-list.png')
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=jpopen]'); await pg.wait_for_timeout(100); await pg.screenshot(path=SH+'4-sheet.png')
        await pg.click('[data-a=jppick]'); await pg.wait_for_timeout(100); await pg.fill('#jp-amt','2'); await pg.screenshot(path=SH+'5-qty.png')
        await pg.click('[data-a=jpsave]'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=SH+'6-journal.png', full_page=True)
        el=await pg.query_selector('.jbal'); await el.scroll_into_view_if_needed(); await pg.screenshot(path=SH+'7-bal.png')
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150); await stab(pg,'int')
        el=await pg.query_selector('.poffsw'); await el.scroll_into_view_if_needed(); await pg.screenshot(path=SH+'8-settings.png')
        await pg.goto(U+'#/diet/products'); await pg.wait_for_timeout(100); await pg.click('[data-a=pscan]'); await pg.wait_for_timeout(600); await pg.screenshot(path=SH+'9-scan.png')
        print('errs', errs)
        await b.close()
asyncio.run(main()); srv.kill()
