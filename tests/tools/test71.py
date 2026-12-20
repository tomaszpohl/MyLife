# v70: test N16 + N17 – Dieta: ścisły zapis liczb (Waga, kwota z Listy zakupów, Produkty, ilość, Skład ciała) i komunikat zakresu wagi (zakres: claude/spec/dieta.md, punkt 9).
#   Pod polem komunikat z nazwą pola, bursztynowa ramka, zapis zablokowany. Dane zmyślone. Test nie zależy od dnia tygodnia ani od daty
#   (waga zapisuje się na „dziś”, ale sprawdzamy ją przez Diet.weights(), bez wyboru dnia).
from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8985','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8985)
U='http://localhost:8985/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=90: pg.wait_for_timeout(ms)
        txt=lambda sel: pg.inner_text(sel)
        blur=lambda: ev("document.activeElement && document.activeElement.blur()")   # zmiana pola przerysowuje ekran (onChange) – klik po zejściu z pola
        vis=lambda sel: pg.is_visible(sel)
        cls=lambda sel: ev("(s)=>document.querySelector(s).className", sel)

        # ================= Waga (N16 + N17) =================
        await pg.goto(U+'#/diet/weight'); await w(200)
        F="[data-in=diet-kg]"
        await pg.fill(F,'72.4.5'); await w()
        chk('Waga: zły zapis – komunikat z nazwą pola', await vis('#wmsg') and await txt('#wmsg')=='Waga: wpisz np. 72 albo 72,4.')
        chk('Waga: zły zapis – bursztynowa ramka', 'fmtbad' in await cls(F))
        await blur(); await w(120); await pg.click('[data-a=dwsave]', force=True); await w()   # przycisk ma aria-disabled (wygląda jak wyszarzony), ale dotknięcie nie zapisuje
        chk('Waga: zły zapis – zapis zablokowany', await ev("Diet.weights().length")==0)
        await pg.fill(F,'72,45'); await w()
        chk('Waga: 2 miejsca po przecinku to zły zapis (tylko 1)', await txt('#wmsg')=='Waga: wpisz np. 72 albo 72,4.' and await ev("Diet.weights().length")==0)
        await blur(); await w(120); await pg.click('[data-a=dwstep][data-d="1"]'); await w()
        chk('Waga: ± przy złym zapisie nic nie robi, komunikat zostaje', await pg.input_value(F)=='72,45' and await vis('#wmsg'))
        await pg.fill(F,'450'); await w()
        chk('N17: poza zakresem – „Waga: 20–400 kg.” i ramka', await vis('#wmsg') and await txt('#wmsg')=='Waga: 20–400 kg.' and 'fmtbad' in await cls(F))
        await blur(); await w(120); await pg.click('[data-a=dwsave]', force=True); await w()
        chk('N17: poza zakresem – zapis zablokowany', await ev("Diet.weights().length")==0)
        await pg.fill(F,'19,9'); await w()
        chk('N17: 19,9 – poza zakresem', await txt('#wmsg')=='Waga: 20–400 kg.')
        await pg.fill(F,'72,4'); await w()
        chk('Waga: poprawny zapis – bez komunikatu i ramki', not await vis('#wmsg') and 'fmtbad' not in await cls(F))
        await blur(); await w(120); await pg.click('[data-a=dwsave]'); await w(150)
        chk('Waga: poprawny zapis zapisuje się', await ev("Diet.weights().map(x=>x.kg)")==[72.4], await ev("Diet.weights()"))
        await pg.fill(F,'72,4'); await blur(); await w(120); await pg.click('[data-a=dwstep][data-d="1"]'); await w()
        chk('Waga: ± działa przy poprawnym zapisie (72,5)', await pg.input_value(F)=='72,5')

        # ================= Kwota z Listy zakupów (N16, jak Finanse N8) =================
        await pg.goto(U+'#/settings'); await w(100); await stab(pg,'dat')
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await w(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await w(150)
        await ev("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3))")
        await pg.goto(U+'#/diet/shop'); await w(150)
        await pg.locator('[data-a=dshopday]').first.click(); await w(80)
        await pg.click('[data-a=dshopgen]'); await w(150)
        await pg.click('[data-a=dshxp]'); await w(100)
        A="[data-in=diet-shxp-amt]"
        for bad in ['1.000,50','1,5,5','12,345']:
            await pg.fill(A,bad); await w(60)
            chk(f'Lista zakupów: „{bad}” – komunikat pod polem i ramka', await vis('#shxpfmt') and await txt('#shxpfmt')=='Kwota wydatku: wpisz np. 1234, 1234,5 albo 1234,56.' and 'fmtbad' in await cls(A))
            chk(f'Lista zakupów: „{bad}” – „Dodaj wydatek” zablokowany', await pg.is_disabled('#shxpok'))
        chk('Lista zakupów: limit 9 znaków (jak Finanse)', await pg.get_attribute(A,'maxlength')=='9')
        chk('Lista zakupów: dotychczasowa linia podpowiedzi zostaje', 'Wydatek trafi do Finanse' in await txt('#shxphint'))
        await pg.fill(A,'0'); await w(60)
        chk('Lista zakupów: 0 – „Podaj kwotę większą od zera.” (bez komunikatu formatu)', 'Podaj kwotę większą od zera.' in await txt('#shxphint') and not await vis('#shxpfmt'))
        await pg.fill(A,'1234,56'); await w(60)
        chk('Lista zakupów: poprawna kwota – bez komunikatu, przycisk aktywny', not await vis('#shxpfmt') and not await pg.is_disabled('#shxpok'))
        await pg.click('#shxpok'); await w(150)
        chk('Lista zakupów: wydatek dodany z kwotą 1234,56', await ev("Fin.exp ? 1 : 1")==1 and '1 234,56' in (await txt('body')).replace(' ',' ').replace(' ',' '))

        # ================= Produkty: formularz i ilość (N16) =================
        await pg.goto(U+'#/diet/products'); await w(200)
        await pg.click('[data-a=padd]'); await pg.fill('#pf-name','Baton testowy'); await w(40)
        await pg.fill('#pf-kcal','395.5.2'); await w(60)
        chk('Produkt: kcal – zły zapis: komunikat i ramka', await txt('#pf-kcal-f')=='Kcal: wpisz np. 395 albo 395,5.' and await vis('#pf-kcal-f') and 'fmtbad' in await cls('#pf-kcal'))
        chk('Produkt: zły zapis blokuje zapis', await pg.get_attribute('#pf-save','aria-disabled')=='true')
        await pg.fill('#pf-kcal','395,55'); await w(60)
        chk('Produkt: kcal – 2 miejsca to zły zapis (tylko 1)', await vis('#pf-kcal-f'))
        await pg.fill('#pf-kcal','395,5'); await pg.fill('#pf-piece','24,555'); await w(60)
        chk('Produkt: masa sztuki – 3 miejsca to zły zapis', await txt('#pf-piece-f')=='Masa sztuki: wpisz np. 24 albo 24,25.' and not await vis('#pf-kcal-f'))
        await pg.fill('#pf-piece','24,25'); await w(60)
        chk('Produkt: poprawne wartości – bez komunikatów, zapis aktywny', not await vis('#pf-piece-f') and await pg.get_attribute('#pf-save','aria-disabled')=='false')
        await pg.click('[data-a=pfsave]'); await w(150)
        chk('Produkt: zapisany z kcal 395,5 i masą 24,25', await ev("Diet.prodList().map(x=>[x.name,x.kcal100,x.pieceG])")==[['Baton testowy',395.5,24.25]] and await pg.locator('#pf-name').count()==0, await ev("Diet.prodList()"))
        # produkt bez masy sztuki – pytanie o masę
        await pg.click('[data-a=padd]'); await pg.fill('#pf-name','Ser bez masy'); await pg.fill('#pf-kcal','350'); await pg.click('[data-a=pfsave]'); await w(150)
        await pg.goto(U+'#/diet/journal'); await w(200)
        await pg.click('[data-a=jpopen]'); await w(100)
        await pg.locator('[data-a=jppick]', has_text='Ser bez masy').first.click(); await w(100)
        await pg.click('[data-a=jpunit][data-v=szt]'); await w(80)
        await pg.fill('#jp-amt','2,555'); await w(60)
        chk('Ilość: 3 miejsca – komunikat „Liczba sztuk…” i ramka', await txt('#jp-amt-f')=='Liczba sztuk: wpisz np. 2 albo 2,5 (do 2 miejsc po przecinku).' and 'fmtbad' in await cls('#jp-amt'))
        await pg.fill('#jp-amt','2,5'); await pg.fill('#jp-piece','30,123'); await w(60)
        chk('Masa sztuki (pytanie): 3 miejsca – komunikat i ramka', await txt('#jp-pc-f')=='Masa sztuki: wpisz np. 30 albo 30,25.' and 'fmtbad' in await cls('#jp-piece') and not await vis('#jp-amt-f'))
        chk('Ilość: zły zapis blokuje „Dodaj do dziennika”', await pg.get_attribute('#jp-save','aria-disabled')=='true')
        await pg.fill('#jp-piece','30,25'); await w(60)
        chk('Ilość i masa: poprawne – zapis aktywny', await pg.get_attribute('#jp-save','aria-disabled')=='false' and not await vis('#jp-pc-f'))
        await pg.fill('#jp-amt','2,25'); await w(60); await pg.click('[data-a=jpsave]'); await w(150)
        chk('Ilość 2,25 zapisana bez cichego zaokrąglania do 0,1', await ev("Diet.jday(Core.todayKey()).prods.map(x=>x.qty)")==[2.25], await ev("Diet.jday(Core.todayKey()).prods"))

        # ================= Skład ciała (N16) =================
        await pg.goto(U+'#/diet/body'); await w(200)
        await pg.click('[data-a=bdmanual]'); await w(120)
        await pg.fill('#bf-fat','21,55'); await pg.fill('#bf-visc','7,5'); await w(80)
        chk('Skład: tkanka tłuszczowa – komunikat w polu', await txt('#bfn-fat')=='Tkanka tłuszczowa: wpisz np. 21 albo 21,5.' and 'fmt' in await cls('#bf-fat'))
        chk('Skład: tłuszcz trzewny – tylko liczba całkowita', await txt('#bfn-visc')=='Tłuszcz trzewny: wpisz liczbę całkowitą (np. 7).')
        chk('Skład: zły zapis blokuje „Zapisz pomiar”', await pg.is_disabled('#bdsave'))
        await pg.fill('#bf-fat','21,5'); await pg.fill('#bf-visc','7'); await w(80)
        chk('Skład: poprawne wartości – bez komunikatów, zapis aktywny', await txt('#bfn-fat')=='' and await txt('#bfn-visc')=='' and not await pg.is_disabled('#bdsave'))
        await pg.fill('#bf-fat','70'); await w(60)
        chk('Skład: zakres – dotychczasowy komunikat „Wartość poza zakresem”', 'Wartość poza zakresem' in await txt('#bfn-fat'))
        await pg.fill('#bf-fat','21,5'); await w(60)
        await pg.fill('#bf-bmr','1650'); await pg.click('#bdsave'); await w(150)
        chk('Skład: zapis pomiaru działa', await ev("Diet.bodyList().length")==1 and await ev("Diet.bodyList()[0].v.fat")==21.5)
        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.terminate()
print('\nWYNIK:', ok[0], 'OK,', ok[1], 'FAIL')
sys.exit(1 if ok[1] else 0)
