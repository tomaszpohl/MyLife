# Porównanie wyglądu przed i po zmianie w CSS: zrzuty ekranów i wyliczone style wszystkich elementów.
# Nie jest testem z run.py. Dane zmyślone; wyniki zapisuje poza repozytorium.
#   py tests/tools/zrzuty.py zrob <folder> [<folder aplikacji>]
#   py tests/tools/zrzuty.py porownaj <folder przed> <folder po>
import asyncio, gzip, json, os, socket, subprocess, sys
from paths import PDF, ROOT, OUT, wait_port, stab

ONLY = [x for x in os.environ.get('ZRZUTY_ONLY', '').split(',') if x]
PORT = int(os.environ.get('ZRZUTY_PORT', 8899))   # v87: drugi port pozwala zrobić zrzuty dwóch wersji równolegle
TIME = '2026-12-16T10:00:00'          # stała data i godzina (środa)
SHOT = (390, 844)                     # zrzuty i style
SMALL = (360, 640)                    # tylko style: reguły @media dla małych ekranów
# v88: ZRZUTY_FONTY=<folder fonts/ nowej wersji> – starsza aplikacja (z Google Fonts w index.html) dostaje te same pliki czcionek
# zamiast pobierania z internetu, więc porównanie „przed” i „po” ma te same czcionki. Bez zmiennej czcionki Google są blokowane (czcionki systemowe).
FONTY = os.environ.get('ZRZUTY_FONTY', '')

RANDOM = "(()=>{let s=1;Math.random=()=>(s=(s*16807)%2147483647)/2147483647;})()"
NOANIM = "*,*::before,*::after{transition:none!important;animation:none!important;caret-color:transparent!important}"

SEED = """()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
 for (let i=0;i<14;i++){ const b=Core.blankTask(T); b.title='Zadanie numer '+(i+1)+(i%3?'':' z dłuższym tytułem'); if(i<3) b.time='1'+i+':00'; Core.upsert(b); }
 TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-40),rep:{type:'daily'},habit:true});
 const S=(kg,r)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:r}]});
 for (let i=0;i<12;i++) Train.upsert({id:0,d:A(-3*i),name:'Klatka '+i,tags:['siłowy'],ex:[S(40+i,10),{name:'Rower',kind:'car',min:20,iv:false,ivs:[],watts:150+i,km:5}]});
 const ex=[]; for(let i=0;i<30;i++) ex.push({date:A(-i),desc:'Wydatek '+i,amt:10+i,cat:Fin.activeCats()[i%5].id}); Fin.addExpenses(ex);
 Fin.addIncome({date:A(-5),desc:'Pensja',amt:8000,cat:Fin.ICATS[0].id});
 Fin.addItem && Fin.addItem('a','Konto',10000); Fin.addItem && Fin.addItem('l','Kredyt',3000);
 for(let i=0;i<6;i++) Settle.addDebt(i%2?'owe':'recv','Osoba '+i,100+i,'za coś',A(-i));
 const g=Settle.addGroup('Wyjazd',['Ja','Ania','Bartek']); for(let i=0;i<8;i++) Settle.addPay(g.id,['Ja','Ania','Bartek'][i%3],50+i,'płatność '+i,T,[]); Settle.setMe(g.id,'Ja');
 ['Woda 2 l','Czytanie 20 min','Spacer 30 min','Medytacja','Bez słodyczy','Joga'].forEach((n,i)=>Habits.upsert({name:n,color:'#5BD0E8',days:[],sync:i<3}));
 for(let i=0;i<10;i++) Diet.setWeight && Diet.setWeight(A(-i), 84-i*0.1);
 const u=Core.blankTask(T); u.title='Zadanie z podzadaniami'; u.time='08:00'; u.subs=[{id:Core.newSubId(),title:'Pierwszy krok'},{id:Core.newSubId(),title:'Drugi krok'}]; const v=Core.upsert(u);
 const plan=Train.planUpsert({id:0,name:'Plan A',tags:['siłowy'],ex:[S(50,8)]});
 localStorage.setItem('mylife.shortcuts.v1', JSON.stringify({ids:['fin:Wydatki','diet:Lista zakupów','train:Postępy'],bar:true,labels:true}));
 return { g:g.id, t:Core.all()[0].id, w:Train.list()[0].id, u:v.id };
}"""

# style każdego elementu (także ::before i ::after), klucz = ścieżka w drzewie bez nazw klas
# (zmiana samych klas nie może dawać różnic „inne drzewo”)
STYLES = """()=>{ const out={}; const names=[...getComputedStyle(document.body)].filter(n=>!n.startsWith('--'));
 const walk=(e,path)=>{ for (const ps of [null,'::before','::after','::placeholder']) {
     if (ps==='::placeholder' && !e.placeholder) continue;
     const s=getComputedStyle(e,ps); if ((ps==='::before'||ps==='::after') && (s.content==='none'||s.content==='normal')) continue;
     out[path+(ps||'')]=names.map(n=>s.getPropertyValue(n)); }
   [...e.children].forEach((c,i)=>walk(c,path+'>'+c.tagName.toLowerCase()+':'+i)); };
 walk(document.body,'body'); return {names, els:out}; }"""

BOTTOM = "()=>{ let n=0; document.querySelectorAll('#app, #app *').forEach(e=>{ if(/(auto|scroll)/.test(getComputedStyle(e).overflowY) && e.scrollHeight>e.clientHeight+2){ e.scrollTop=e.scrollHeight; n++; } }); return n; }"


def act(name):
    # selektor składany, żeby raport pokrycia akcji w run.py nie liczył tego narzędzia jako testu
    return f'[data-{"a"}={name}]'


# v84: dane „bogate” (na bazie SEED) – ekrany i okna Finansów i Treningu, których podstawowe dane nie pokazują
SEED_RICH = """()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n), M=T.slice(0,7);
 const it=(t,n,v,q)=>Fin.addItem(t,n,v,q);
 const lok=it('a','Lokata',5000), obl=it('a','Obligacje',8000), etf=it('a','Fundusz ETF',4000), wak=it('a','Konto wakacyjne',1500);
 const nowe=it('a','Bez historii',100,true);
 Fin.updateItem(lok.id,5600); Fin.renameItem(lok.id,'Lokata roczna'); Fin.updateItem(lok.id,5200);
 const kr=it('l','Karta',900); Fin.updateItem(kr.id,400);
 Fin.setCushGoal(3000,6); Fin.cushAddNew('Poduszka gotówka',4000,50); Fin.cushLink(obl.id,30);
 Fin.goalSave({name:'Wakacje',target:4000,aid:wak.id}); Fin.goalSave({name:'Rower',target:2000,saved:2500}); Fin.goalSave({name:'Remont',target:20000,saved:3000});
 [['Emerytura',500,A(-3)],['Emerytura',700,A(-40)],['Mieszkanie',300,A(-5)],['Zapas',200,A(-70)]].forEach(([g,a,d])=>Fin.invSave({amt:a,goal:g,d:d}));
 Fin.invGoalAdd('Własny fundusz');
 Fin.retSave({aid:etf.id,goals:['Emerytura']}); Fin.retSave({aid:lok.id,goals:['Mieszkanie']});
 const c=Fin.activeCats()[0].id, c2=Fin.activeCats()[1].id;
 Fin.planSet('2026-11',c,500); Fin.planSet('2026-11',c2,100); Fin.planSet(M,c,50);
 Fin.addIncome({date:A(-2),desc:'Zlecenie',amt:1200,cat:Fin.ICATS[1].id});
 Settle.addDebt('owe','Marek',120,'bilety',A(-2)); Settle.addDebt('owe','Marek',80,'obiad',A(-1));
 const reg=['siłowy','nogi']; const ids=Train.list().map(w=>w.id);
 Train.tagAdd('nogi','#F2B94B',{}); Train.tagAdd('siłowy','#5BD0E8',{});
 TrainMus.set('Wyciskanie','chest',['triceps','shoulders']); TrainMus.set('Przysiad','quads',['glutes']);
 const S=(n,kg,r,bw)=>({name:n,kind:'str',bw:!!bw,sets:[{n:3,kg:kg,reps:r}]});
 const car={name:'Bieg',kind:'car',min:30,iv:true,ivs:[{work:30,rest:30,rounds:10}],watts:180,km:5};
 Train.upsert({id:0,d:T,name:'Nogi i cardio',tags:['nogi','siłowy'],ex:[S('Przysiad',80,8),car,S('Nowe ćwiczenie',10,10),S('Pompki',0,15,true)]});
 Train.upsert({id:0,d:A(-8),name:'Nogi',tags:['nogi'],ex:[S('Przysiad',75,8),{name:'Bieg',kind:'car',min:20,iv:false,ivs:[],watts:160,km:3}]});
 Train.upsert({id:0,d:A(-1),name:'Z zegarka',tags:[],src:'polar',pid:'p-src',sport:'RUNNING',pol:{kcal:320,hrAvg:140,hrMax:170},ex:[{name:'Bieg',kind:'car',min:40,iv:false,ivs:[],watts:null,km:7}]});
 const q=(pid,d,start)=>Train.polQAdd({pid:pid,d:d,start:start,name:'Siłowy',min:55,kcal:400,hrAvg:120,hrMax:160,load:50});
 q('p-1',T,'09:00'); q('p-2',A(-3),'18:00'); q('p-3',A(-6),'17:00'); q('p-4',A(-20),'17:00');
 const L=Train.list(), find=(d,n)=>L.find(w=>w.d===d && (!n||w.name===n));
 Train.polLink(find(A(-3)).id,'p-2',false); Train.polLink(find(A(-6)).id,'p-3',true);
 const pl=Train.planUpsert({id:0,name:'Plan B – długi',tags:['nogi'],ex:[S('Przysiad',60,10),S('Wyciskanie',40,10),S('Martwy ciąg',70,5),S('Pompki',0,12,true),car]});
 return { lok:lok.id, src:find(A(-1),'Z zegarka').id, linked:find(A(-3)).id, legs:find(T,'Nogi i cardio').id, plan:pl.id };
}"""


def extra(ids, r):
    """(nazwa, adres, kroki) – dla danych „bogatych”; krok to selektor, ('fill', selektor, tekst) albo ('prep', js)"""
    a = lambda name, **kw: act(name) + ''.join(f'[data-{k}="{v}"]' for k, v in kw.items())
    f = lambda sel, v: ('fill', sel, v)
    fin = lambda k: f'[data-in="{k}"]'
    e = lambda n, url, *st: ('x_' + n, url, list(st))
    add = a('faddopen')
    cat = [a('fcatdd'), '.fddopt']
    out = [e('fin', '#/fin'), e('fin_dodane', '#/fin', add, f(fin('fin-amt'), '12,50'), *cat, a('faddnow')),
           e('wyd_kal', '#/fin/exp', add, a('fcalopen', c='add')), e('wyd_kat_lista', '#/fin/exp', add, a('fcatdd')),
           e('wyd_kat_brak', '#/fin/exp', add, a('fcatdd'), f(fin('fin-catq'), 'zzz')),
           e('wyd_blad', '#/fin/exp', add, a('faddnow')),
           e('wyd_szkic', '#/fin/exp', add, f(fin('fin-amt'), '12,50'), *cat, a('fadddraft')),
           e('wyd_szkic_edycja', '#/fin/exp', add, f(fin('fin-amt'), '12,50'), *cat, a('fadddraft'), a('fdeedit')),
           e('wyd_edycja', '#/fin/exp', a('fexedit')), e('wyd_usuniete', '#/fin/exp', a('fexedit'), a('faddclose')),
           e('wyd_cofnij', '#/fin/exp', ('prep', "Fin.removeExpense(Fin.expenses()[0].id)")),
           e('wyd_dzien', '#/fin/exp', a('feday', k='2026-12-16')),
           e('wyd_okres_pusty', '#/fin/exp/cat', a('feperiod', v='day'), *[a('fenav', d='-1')] * 20),
           # po przeładowaniu ekran wraca na zakładkę „Lista” – stąd dodatkowe kliknięcie „Kategorie”
           e('wyd_pusty', '#/fin/exp/cat', ('prep', "Fin.expenses().slice().forEach(x=>Fin.removeExpense(x.id))"), a('fetab', v='cat')),
           e('wyd_kat_wybrana', '#/fin/exp', add, a('fcatdd'), '.fddopt', a('fcatdd')),
           e('wyd_kat', '#/fin/exp/cat', '.fcatrow button'), e('wyd_zakres', '#/fin/exp/cat', a('feperiod', v='range'), a('fcalopen', c='efrom')),
           e('kat_wlasne_puste', '#/fin/exp', add, a('fcatsopen'), a('fcatmode', v='custom'), a('fcatadd')),
           e('kat_wlasne', '#/fin/exp', ('prep', "Fin.addCustomCat('Hobby')"), add, a('fcatsopen'), a('fcatmode', v='custom')),
           e('kat_brak_w_oknie', '#/fin/exp', ('prep', "Fin.setCatMode('custom')"), add, a('fcatdd')),
           e('plan', '#/fin/plan'), e('plan_potwierdz', '#/fin/plan', a('fpcopy')), e('plan_rok', '#/fin/plan', a('fpscope', v='year')),
           e('plan_skopiuj', '#/fin/plan', ('prep', "Fin.planSet('2026-12',Fin.activeCats()[0].id,0)")),
           e('cele', '#/fin/goals'), e('cel_nowy', '#/fin/goals', a('fgnew')),
           e('cel_edycja', '#/fin/goals', a('fgedit')), e('cel_usun', '#/fin/goals', a('fgedit'), a('fgdelask')),
           e('inw', '#/fin/inv'), e('inw_nowa', '#/fin/inv', a('fvnew')), e('inw_cele', '#/fin/inv', a('fvnew'), a('fvdd')),
           e('inw_edycja', '#/fin/inv', a('fvtab', v='hist'), a('fvedit')), e('inw_usun', '#/fin/inv', a('fvtab', v='hist'), a('fvedit'), a('fvdelask')),
           e('inw_roi', '#/fin/inv', a('fvtab', v='roi')), e('inw_roi_nowe', '#/fin/inv', a('fvtab', v='roi'), a('fvrdnew')),
           e('inw_roi_edycja', '#/fin/inv', a('fvtab', v='roi'), a('fvrdedit')),
           e('inw_roi_wszystkie', '#/fin/inv', ('prep', "Fin.items().filter(i=>i.type==='a'&&!Fin.retLinks().some(l=>l.aid===i.id)).forEach((i,n)=>{ Fin.invSave({amt:10,goal:'G'+n,d:'2026-12-01'}); Fin.retSave({aid:i.id,goals:n?['G'+n]:['G0','Zapas','Własny fundusz']}); })"), a('fvtab', v='roi'), a('fvrdnew')),
           e('inw_historia', '#/fin/inv', a('fvtab', v='hist')), e('inw_historia_pusta', '#/fin/inv', a('fvtab', v='hist'), a('fvhmode', v='m'), a('fvhnav', d='-1'), a('fvhnav', d='-1'), a('fvhnav', d='-1'), a('fvhnav', d='-1')),
           e('majatek', '#/fin/worth'), e('majatek_listy', '#/fin/worth', a('fwsec', v='a'), a('fwsec', v='l'), a('fwsec', v='h')),
           e('majatek_filtr', '#/fin/worth', a('fwsec', v='h'), a('fwhf', v=r['lok'])),
           e('majatek_filtr_bez_historii', '#/fin/worth', a('fwsec', v='h'), '.fhfc:has-text("Bez historii")'),
           # stare wpisy historii (bez rodzaju zmiany) i pozycja bez żadnego wpisu
           e('majatek_historia_stara', '#/fin/worth', ('prep', "const k='mylife.fin.v1', d=JSON.parse(localStorage.getItem(k)); d.worth.hist.push({d:'2026-12-01',net:100,note:'Stary wpis'}); d.worth.items.push({id:'w-x',type:'a',name:'Stara pozycja',val:10}); localStorage.setItem(k,JSON.stringify(d))"), a('fwsec', v='h')),
           e('majatek_historia_brak', '#/fin/worth', ('prep', "const k='mylife.fin.v1', d=JSON.parse(localStorage.getItem(k)); d.worth.hist=[]; localStorage.setItem(k,JSON.stringify(d))"), a('fwsec', v='h'), '.fhfc:has-text("Obligacje")'),
           e('majatek_puste', '#/fin/worth', ('prep', "const k='mylife.fin.v1', d=JSON.parse(localStorage.getItem(k)); d.worth.items=[]; d.worth.hist=[]; localStorage.setItem(k,JSON.stringify(d))"), a('fwsec', v='a'), a('fwsec', v='h')),
           e('inw_roi_puste', '#/fin/inv', ('prep', "Fin.retLinks().slice().forEach(l=>Fin.retRemove(l.id))"), a('fvtab', v='roi')),
           e('majatek_edycja', '#/fin/worth', a('fwsec', v='a'), '.fitem:has-text("Obligacje")'),
           e('majatek_usun', '#/fin/worth', a('fwsec', v='a'), '.fitem:has-text("Obligacje")', a('fwremove')),
           e('majatek_usun_wolne', '#/fin/worth', a('fwsec', v='a'), '.fitem:has-text("Bez historii")', a('fwremove')),
           e('majatek_dlug_jeden', '#/fin/worth', a('fwsec', v='l'), '.fitem:has-text("Osoba 1")'),
           e('majatek_dlug_wiele', '#/fin/worth', a('fwsec', v='l'), '.fitem:has-text("Marek")'),
           e('majatek_dlug_usun', '#/fin/worth', a('fwsec', v='l'), '.fitem:has-text("Marek")', a('fwremove')),
           e('majatek_nowa', '#/fin/worth', a('fwaddopen')),
           e('poduszka', '#/fin/cush'), e('poduszka_cel', '#/fin/cush', a('fcgoal')), e('poduszka_nowy', '#/fin/cush', a('fcnew')),
           e('poduszka_z_aktywow', '#/fin/cush', a('fclink')), e('poduszka_edycja', '#/fin/cush', a('fcedit')),
           e('poduszka_brak_aktywow', '#/fin/cush', ('prep', "Fin.items().filter(i=>i.type==='a'&&!Fin.inCush(i.id)&&!Fin.goalOf(i.id)).forEach(i=>Fin.cushLink(i.id,1))"), a('fclink')),
           e('poduszka_pusta', '#/fin/cush', ('prep', "Fin.cushComps().forEach(x=>Fin.cushRemove(x.k.id))")),
           e('wynik', '#/fin/result'), e('wynik_zakres', '#/fin/result', a('frperiod', v='range'), a('fcalopen', c='rfrom')),
           e('wynik_przychod', '#/fin/result', a('fraddopen')), e('wynik_przychod_edycja', '#/fin/result', a('fredit')),
           e('wynik_pusty', '#/fin/result', a('frnav', d='-1'), a('frnav', d='-1'), a('frnav', d='-1'), a('frnav', d='-1')),
           # Trening
           e('tr', '#/train'), e('tr_flash', f"#/train/edit/{r['legs']}", a('trsave')),
           e('tr_usuniety', f"#/train/edit/{r['legs']}", a('trdelask'), a('trdelyes')),
           e('tr_kat_pusta', '#/train/history', ('prep', "Train.tags().slice().forEach(t=>Train.tagRemove(t,{}))"), a('trcatopen')),
           e('tr_dzien_pusty', '#/train/day', ('prep', "Train.list().slice().forEach(w=>Train.remove(w.id))")),
           e('tr_plany_puste', '#/train/plan', ('prep', "Train.plans().slice().forEach(x=>Train.planRemove(x.id))")),
           e('tr_postepy_jeden', '#/train/progress', a('trdd'), '.bdopt:has-text("Nowe ćwiczenie")'),
           e('tr_hist', '#/train/history'), e('tr_polar_kolejka', '#/train/history', a('trqtog')),
           e('tr_polar_auto', '#/train/history', a('trqtog'), a('trqauto')),
           e('tr_polar_bez_wolnych', '#/train/history', ('prep', "Train.polFree().slice().forEach(w=>Train.remove(w.id))"), a('trqtog')),
           e('tr_historia_pusta', '#/train/history', ('prep', "Train.list().slice().forEach(w=>Train.remove(w.id))")),
           e('tr_kat', '#/train/history', a('trcatopen'), a('trcatadd')),
           e('tr_kat_edycja', f"#/train/edit/{r['legs']}", a('trcatopen'), a('trcatadd')),
           e('tr_dzien', f"#/train/day/{r['legs']}"), e('tr_dzien_partie', f"#/train/day/{r['legs']}", a('trmfold')),
           e('tr_dzien_polar', f"#/train/day/{r['src']}"), e('tr_dzien_polaczony', f"#/train/day/{r['linked']}"),
           e('tr_dzien_sesje', f"#/train/day/{ids['w']}", a('trqpk')),
           e('tr_dzien_brak_sesji', f"#/train/day/{ids['w']}", ('prep', "Train.polQ().forEach(q=>Train.polSkip(q.pid)); localStorage.setItem('mylife.polar.v1', JSON.stringify({url:'https://x.example',on:true,token:'t'}))"), a('trqpk')),
           e('tr_dzien_duplikat', f"#/train/day/{r['legs']}", ('prep', f"const w=Train.get({r['legs']}); Train.planUpsert({{id:0,name:'Kopia',tags:[],ex:w.ex}})"), a('trplancopy')),
           e('tr_plany', '#/train/plan'), e('tr_plan_zaplanowany', '#/train/plan', a('trsched'), a('dppick', k='2026-12-18')),
           e('tr_nowy', '#/train/edit/new', a('trsave')),
           e('tr_edycja', f"#/train/edit/{r['legs']}"), e('tr_edycja_bledy', f"#/train/edit/{r['legs']}", ('fill', '[data-in="train-kg"]', 'x'), a('trsave')),
           e('tr_edycja_usun', f"#/train/edit/{r['legs']}", a('trdelask')),
           e('tr_edycja_polar', f"#/train/edit/{r['src']}"), e('tr_edycja_polaczony', f"#/train/edit/{r['linked']}"),
           e('tr_partie_okno', f"#/train/edit/{r['legs']}", a('trmpopen')),
           e('tr_partie_puste', f"#/train/edit/{r['legs']}", '.tmusneed button'),
           e('tr_plan_edycja', f"#/train/plan/{r['plan']}"), e('tr_plan_filtr', f"#/train/plan/{r['plan']}", '.tmfchip'),
           e('tr_plan_usun', f"#/train/plan/{r['plan']}", a('trdelask')), e('tr_plan_nowy', '#/train/plan/new', a('trpsave')),
           e('tr_z_planu', '#/train/plan', a('trplanuse')),
           e('tr_postepy', '#/train/progress', a('trtab')), e('tr_postepy_lista', '#/train/progress', a('trdd')),
           e('tr_postepy_cardio', '#/train/progress', a('trdd'), '.bdopt:has-text("Bieg")', a('trtab')),
           e('tr_wg_kat', '#/train/progress', a('trpview', v='tag')), e('tr_wg_kat_lista', '#/train/progress', a('trpview', v='tag'), a('trtdd')),
           e('tr_wg_kat_kcal', '#/train/progress', a('trpview', v='tag'), a('trtm', v='kcal')),
           e('tr_wg_kat_tetno', '#/train/progress', a('trpview', v='tag'), a('trtm', v='hr')),
           e('tr_wg_kat_brak', '#/train/progress', ('prep', "Train.tags().slice().forEach(t=>Train.tagRemove(t,{}))"), a('trpview', v='tag')),
           e('tr_wg_partii', '#/train/progress', a('trpview', v='mus'), a('trmpid', m='quads')),
           e('tr_wg_partii_bez_cw', '#/train/progress', a('trpview', v='mus'), a('trmpid', m='calves')),
           e('tr_wg_partii_pusty', '#/train/progress', a('trpview', v='mus'), *[f'[data-{"a"}=trmwk][aria-label="Poprzedni tydzień"]'] * 9),
           e('tr_brak_cwiczen', '#/train/progress', ('prep', "Train.list().slice().forEach(w=>Train.remove(w.id))")),
           e('tr_katalog', '#/train/catalog'), e('tr_katalog_nowe', '#/train/catalog', a('trxcnew'), ('force', a('trxcsave'))),
           e('tr_katalog_edycja', '#/train/catalog', a('trxcopen')), e('tr_katalog_usun', '#/train/catalog', a('trxcopen'), a('trxcdelask')),
           e('tr_katalog_usuniete', '#/train/catalog', a('trxcopen'), a('trxcdelask'), a('trxcdelyes')),
           e('tr_cykliczne', '#/train/recur')]
    return out



# v87 (Planer 3): zadania z innych modułów z podzadaniami (zwrot, plan treningu, Nawyki, Cele) i zadanie własne – kolory podzadań
SEED_MOD = """const k=Core.todayKey(), subs=()=>[{id:'s1',title:'Pierwszy krok'},{id:'s2',title:'Drugi krok'}];
 Settle.addDebt('recv','Ola',10,'obiad',k,k);
 const pl=Train.planUpsert({name:'Plan siłowy',ex:[],tags:[]}); Train.schedule(pl.id,k);
 Core.all().filter(t=>t.debt||t.tplan).forEach(t=>{ t.subs=subs(); Core.upsert(t); Core.toggleSub(t.id,k,'s1'); });
 const g=Goals.upsert({name:'Zdrowie',status:'active'}).goal; g.ms=[{id:1,name:'Etap',steps:[{id:1,name:'Krok A',done:false},{id:2,name:'Krok B',done:true}],due:null,done:false}]; Goals.upsert(Object.assign({},g,{id:g.id})); """

def screens(ids, mid):
    """(nazwa, adres, akcje do kliknięcia)"""
    r = lambda name, url, *clicks: (name, url, list(clicks))
    plain = ['', 'today', 'summary', 'plan/day', 'plan/week', 'plan/month', 'task/new', f"task/{ids['t']}", 'settings', 'syncerr', 'notif', 'search', 'shortcuts',
             'diet', 'diet/menus', f'diet/menu/{mid}', 'diet/plan', 'diet/shop', 'diet/journal', 'diet/weight', 'diet/body',
             'fin', 'fin/worth', 'fin/exp', 'fin/exp/cat', 'fin/plan', 'fin/cush', 'fin/goals', 'fin/inv', 'fin/result',
             'train', 'train/plan', 'train/plan/new', 'train/cal', 'train/history', 'train/progress', 'train/recur', 'train/edit/new', f"train/day/{ids['w']}",
             'settle', 'settle/debts', 'settle/debts/owe', 'settle/groups', f"settle/group/{ids['g']}", f"settle/calc/{ids['g']}",
             'habits', 'habits/progress', 'habits/edit/new', 'goals', 'goals/edit/new']
    out = [r(u.replace('/', '_') or 'glowny', '#/' + u) for u in plain]
    tab = lambda v: act('sttab') + f'[data-v={v}]'   # v97: zakładki Ustawień (od v91)
    out += [r('okno_kopia', '#/settings', tab('dat'), act('export')),
            r('ustawienia_dane', '#/settings', tab('dat')), r('ustawienia_integracje', '#/settings', tab('int')),
            r('okno_wydatek', '#/fin/exp', act('faddopen')),
            r('okno_wiecej_fin', '#/fin', act('nbmore')),
            r('okno_wiecej_dieta', '#/diet', act('nbmore')),
            r('zakupy_lista', '#/diet/shop', act('dshopall'), act('dshopgen')),
            r('zakupy_zrodlo', '#/diet/shop', act('dshopall'), act('dshopgen'), act('dshopsrc')),
            r('kategorie', '#/fin/exp', act('faddopen'), act('fcatsopen')),
            r('zadanie_podzadania', f"#/task/{ids['u']}"),
            r('dzien_podzadania', '#/plan/day', f".row-wrap[data-id='{ids['u']}'] " + act('subtog')),
            r('trening_ostatnie', f"#/train/edit/{ids['w']}"),
            r('trening_zaplanuj', '#/train/plan', act('trsched')),
            r('fin_plan_fraza', '#/fin/plan', ('fill', '[data-in="fin-planq"]', 'a')),   # v85: widoczny przycisk czyszczenia frazy (.fpclear)
            r('rozliczenia_przeniesione', f"#/settle/calc/{ids['g']}", act('scmove')),   # v85: „Cofnij” i „Zobacz w Należnościach” (.slink)
            r('katalog', '#/train/catalog'),
            r('dzien_podzadania_moduly', '#/plan/day', ('prep', SEED_MOD), ('all', '.subtog')),   # v87: Planer 3
            r('formularz_zwrot_podzadania', '#/plan/day', ('prep', SEED_MOD + " location.hash='#/task/'+Core.all().find(t=>t.debt).id;")),
            r('formularz_plan_podzadania', '#/plan/day', ('prep', SEED_MOD + " location.hash='#/task/'+Core.all().find(t=>t.tplan).id;")),
            r('tydzien_podzadania_moduly', '#/plan/week', ('prep', SEED_MOD), act('wall'), ('all', '.subtog')),
            r('miesiac_podzadania_moduly', '#/plan/month', ('prep', SEED_MOD), ('all', '.subtog')),
            r('trening_blad', f"#/train/edit/{ids['w']}", ('fill', 'input.tin.n', ''), act('trsave'))]
    return out


async def fonty(ctx):
    """Udaje Google Fonts plikami z folderu FONTY (styles.css nowej wersji ma te same @font-face z tymi samymi zakresami znaków)."""
    import re
    css = open(os.path.join(ROOT, 'styles.css'), encoding='utf-8').read()
    faces = re.findall(r"@font-face\s*\{[^}]*\}", css)
    body = '\n'.join(re.sub(r"url\(fonts/", "url(https://fonts.gstatic.com/", f) for f in faces)
    await ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=body))
    async def file(r):
        n = r.request.url.rsplit('/', 1)[-1]
        with open(os.path.join(FONTY, n), 'rb') as fh: await r.fulfill(status=200, content_type='font/woff2', body=fh.read())
    await ctx.route('https://fonts.gstatic.com/**', file)


async def make(dest, app):
    from playwright.async_api import async_playwright
    os.makedirs(dest, exist_ok=True)
    with socket.socket() as sk:   # cudzy serwer na tym porcie podałby inne pliki niż wskazane – lepiej przerwać
        if sk.connect_ex(('127.0.0.1', PORT)) == 0: sys.exit(f'Port {PORT} jest zajęty (stary serwer?). Zamknij go i uruchom ponownie.')
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, PORT)
    U = f'http://localhost:{PORT}/'
    errs, skipped = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def page(size, state=None):
            ctx = await b.new_context(viewport={'width': size[0], 'height': size[1]}, service_workers='block', locale='pl-PL', timezone_id='Europe/Warsaw')
            if FONTY: await fonty(ctx)
            else: await ctx.route('https://fonts.*/**', lambda route: route.abort())
            await ctx.clock.set_fixed_time(TIME)
            await ctx.add_init_script(RANDOM)
            q = await ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e)))
            await q.goto(U)
            if state is not None:
                await q.evaluate("(s)=>{ localStorage.clear(); const o=JSON.parse(s); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k])); }", state)
                await q.reload()
            await q.wait_for_timeout(200)
            return ctx, q

        ctx, pg = await page(SHOT)
        await pg.goto(U + '#/settings'); await pg.wait_for_timeout(100)
        if await pg.locator(act('sttab')).count(): await stab(pg, 'dat')   # v97: od v91 import PDF i kopia są w zakładce „Dane” (starsze wersje nie mają zakładek)
        if await pg.locator(act('dpickpdf')).count() == 0: await pg.click(act('dsetgroup'))
        async with pg.expect_file_chooser() as fc: await pg.click(act('dpickpdf'))
        await (await fc.value).set_files(PDF); await pg.click(act('dimport')); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click(act('dfirstok')); await pg.wait_for_timeout(150)
        if await pg.locator(act('dsimok')).count(): await pg.click(act('dsimok')); await pg.wait_for_timeout(150)
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3))")
        ids = await pg.evaluate(SEED)
        state = await pg.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage[k]])))")
        mid = await pg.evaluate("Diet.menus()[0].id")
        r = await pg.evaluate(SEED_RICH)
        rich = await pg.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage[k]])))")
        await ctx.close()

        empty = [(f'pusty_{n}', u, []) for n, u in (('glowny', '#/'), ('dzis', '#/today'), ('dzien', '#/plan/day'), ('fin', '#/fin'), ('fin_wydatki', '#/fin/exp'),
                                                    ('rozliczenia', '#/settle'), ('nawyki', '#/habits'), ('cele', '#/goals'), ('trening', '#/train'), ('dieta', '#/diet'), ('podsumowanie', '#/summary'))]
        for tag, size in (('390', SHOT), ('360', SMALL)):
            sdir = os.path.join(dest, f'style{tag}'); os.makedirs(sdir, exist_ok=True)   # plik na ekran – całość nie mieści się w pamięci
            count = 0
            for st, lst in ((state, screens(ids, mid)), (rich, extra(ids, r)), ('{}', empty)):
                for name, url, clicks in lst:
                    if ONLY and not any(name.startswith(o) for o in ONLY): continue   # v87: ZRZUTY_ONLY=a,b – tylko ekrany o tych początkach nazw
                    ctx, q = await page(size, st)          # każdy ekran od świeżego stanu
                    await q.goto(U + url); await q.wait_for_timeout(200)
                    for sel in clicks:
                        if isinstance(sel, tuple) and sel[0] == 'force':   # przycisk z aria-disabled (pokazuje komunikat błędu)
                            await q.locator(sel[1]).first.click(force=True); await q.wait_for_timeout(150); continue
                        if isinstance(sel, tuple) and sel[0] == 'all':   # v87: kliknij wszystkie pasujące elementy (np. rozwiń wszystkie podzadania)
                            for i in range(await q.locator(sel[1]).count()):
                                await q.locator(sel[1]).nth(i).click(); await q.wait_for_timeout(100)
                            continue
                        if isinstance(sel, tuple) and sel[0] == 'prep':
                            await q.evaluate('()=>{ ' + sel[1] + ' }'); await q.reload(); await q.wait_for_timeout(200); continue
                        if isinstance(sel, tuple):
                            await q.locator(sel[1]).first.fill(sel[2]); await q.wait_for_timeout(100); continue
                        if await q.locator(sel).count() == 0:
                            skipped.append(f'{name}: {sel}'); continue
                        await q.locator(sel).first.click(); await q.wait_for_timeout(150)
                    await q.add_style_tag(content=NOANIM)
                    await q.evaluate("()=>document.activeElement && document.activeElement.blur()")
                    await q.wait_for_timeout(150)
                    for suffix in ('', '_dol'):
                        if suffix and not await q.evaluate(BOTTOM): break
                        await q.wait_for_timeout(50)
                        with gzip.open(os.path.join(sdir, name + suffix + '.json.gz'), 'wt', encoding='utf-8') as f:
                            json.dump(await q.evaluate(STYLES), f)
                        count += 1
                        if tag == '390': await q.screenshot(path=os.path.join(dest, name + suffix + '.png'))
                    await ctx.close()
            print(f'{tag}: ekranów ze stylami {count}')
        await b.close()
    srv.kill()
    print('błędy JS:', errs[:3], '| pominięte kliknięcia:', sorted(set(skipped)))


def compare(a, b):
    from PIL import Image, ImageChops
    pa, pb = ({f for f in os.listdir(d) if f.endswith('.png')} for d in (a, b))
    bad = sorted(pa ^ pb)
    for f in bad: print('BRAK PARY', f)
    for f in sorted(pa & pb):
        x, y = Image.open(os.path.join(a, f)).convert('RGB'), Image.open(os.path.join(b, f)).convert('RGB')
        box = ImageChops.difference(x, y).getbbox() if x.size == y.size else (0, 0) + x.size
        if box: bad.append(f); print('RÓŻNY ZRZUT', f, box)
    print(f'zrzutów: {len(pa & pb)}, różnych lub bez pary: {len(bad)}')
    total = 0
    for tag in ('390', '360'):
        x, y = (os.path.join(d, f'style{tag}') for d in (a, b))
        sx, sy = (set(os.listdir(d)) for d in (x, y))
        diff, n = [f'{s}: brak ekranu' for s in sorted(sx ^ sy)], 0
        for s in sorted(sx & sy):
            u_, w_ = (json.load(gzip.open(os.path.join(d, s), 'rt', encoding='utf-8')) for d in (x, y))
            names, ex, ey = u_['names'], u_['els'], w_['els']
            n += len(ex)
            for k in sorted(set(ex) | set(ey)):
                if ex.get(k) == ey.get(k): continue
                if k not in ex or k not in ey: diff.append(f'{s}: inne drzewo {k[-80:]}'); continue
                diff.append(f'{s}: {k[-80:]} ' + ', '.join(f'{nm}: {u} → {v}' for nm, u, v in zip(names, ex[k], ey[k]) if u != v))
        for line in diff[:30]: print('RÓŻNY STYL', tag, line[:300])
        print(f'style {tag}: ekranów {len(sx)}, elementów {n}, różnic {len(diff)}')
        total += len(diff)
    sys.exit(1 if bad or total else 0)


if sys.argv[1:2] == ['zrob']:
    if not os.path.exists(PDF):
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mkmenu.py')], check=True)
    asyncio.run(make(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ROOT))
elif sys.argv[1:2] == ['porownaj']:
    compare(sys.argv[2], sys.argv[3])
else:
    sys.exit('Użycie: zrzuty.py zrob <folder> [<folder aplikacji>] | porownaj <przed> <po>')
