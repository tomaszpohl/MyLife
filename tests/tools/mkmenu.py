"""Zmyślony jadłospis PDF w układzie, który czyta diet-pdf.js. Nie zawiera żadnych prawdziwych danych."""
import os, sys
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab

MOZ = 'Mozzarella light Sottile Gusto BIEDRONKA'
BEAN = 'fasola czerwona (nerkowata), dojrzałe nasiona, w puszce, po odsączeniu, płukana wodą z kranu'


def find_font():
    for p in (r'C:\Windows\Fonts\arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/Library/Fonts/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf'):
        if os.path.exists(p):
            return p
    raise SystemExit('Brak czcionki z polskimi znakami (Arial lub DejaVu Sans).')


def ing(name, g, measure, kcal):
    return (name, g, measure, kcal)


# (nazwa, przepis, składniki)
D = {
    'owsianka': ('Owsianka z jabłkiem', '1. Zalej płatki mlekiem. 2. Gotuj 5 minut. 3. Dodaj jabłko.',
                 [ing('płatki owsiane', 60, '6 x łyżka', 220), ing('mleko 2% tłuszczu', 200, '1 x szklanka', 100),
                  ing('jabłko', 150, '1 x sztuka', 75)]),
    'jajecznica': ('Jajecznica z pomidorem', '1. Rozgrzej masło. 2. Wbij jajka i mieszaj. 3. Podaj z pomidorem.',
                   [ing('jaja kurze całe', 112, '2 x sztuka', 160), ing('pomidor', 120, '1 x sztuka', 22),
                    ing('masło ekstra', 5, '1 x łyżeczka', 37), ing('chleb żytni razowy', 70, '2 x kromka', 160)]),
    'jogurt': ('Jogurt z orzechami', '1. Przełóż jogurt do miski. 2. Posyp orzechami.',
               [ing('jogurt naturalny', 150, '1 x opakowanie', 90), ing('orzechy włoskie', 20, '4 x sztuka', 130),
                ing('jabłko', 100, '1 x sztuka', 50)]),
    'kanapki': ('Kanapki z mozzarellą', '1. Pokrój mozzarellę i pomidory. 2. Ułóż na pieczywie.',
                [ing('chleb żytni razowy', 70, '2 x kromka', 160), ing(MOZ, 62, '0,5 x opakowanie', 100),
                 ing('pomidory koktajlowe', 80, '4 x sztuka', 14)]),
    'chili': ('Chili z fasolą', '1. Podsmaż paprykę na oliwie. 2. Dodaj fasolę i pomidory. 3. Duś 15 minut.',
              [ing('ryż biały', 60, '4 x łyżka', 210), ing(BEAN, 120, '0,5 x puszka', 110),
               ing('papryka czerwona, słodka', 100, '0,5 x sztuka', 32), ing('pomidory z puszki', 150, '0,5 x puszka', 36),
               ing('oliwa z oliwek', 10, '1 x łyżka', 88)]),
    'kurczak': ('Kurczak z ryżem i papryką', '1. Ugotuj ryż. 2. Usmaż kurczaka. 3. Dodaj paprykę.',
                [ing('ryż brązowy', 60, '4 x łyżka', 200), ing('mięso z piersi kurczaka', 150, '1 x porcja', 150),
                 ing('papryka żółta, słodka', 100, '0,5 x sztuka', 30), ing('oliwa z oliwek', 10, '1 x łyżka', 88)]),
    'salatka': ('Sałatka z mozzarellą', '1. Pokrój warzywa. 2. Dodaj mozzarellę. 3. Skrop oliwą.',
                [ing('mix sałat', 80, '4 x garść', 14), ing('mozzarella, z pełnego mleka', 60, '0,5 x kulka', 170),
                 ing('papryka zielona, słodka', 60, '0,5 x sztuka', 12), ing('oliwa z oliwek', 10, '1 x łyżka', 88)]),
    'twarog': ('Twarożek z rzodkiewką', '1. Rozgnieć twaróg z jogurtem. 2. Dodaj rzodkiewkę.',
               [ing('ser twarogowy półtłusty', 100, '0,5 x opakowanie', 130), ing('jogurt grecki', 40, '2 x łyżka', 38),
                ing('rzodkiewka', 60, '4 x sztuka', 9), ing('chleb pszenny', 60, '2 x kromka', 155)]),
}

SLOTS = ['ŚNIADANIE', 'II ŚNIADANIE', 'OBIAD', 'PODWIECZOREK', 'KOLACJA']


def day_plan(n):
    odd = n % 2 == 1
    first = 'owsianka' if odd else 'jajecznica'
    if n == 11:
        first = 'chili'                     # test sprawdza długą nazwę fasoli w pierwszym posiłku 11. dnia
    return [first, 'jogurt', 'chili' if odd else 'kurczak', 'kanapki' if n % 4 == 0 or n in (1, 6) else 'jogurt',
            'salatka' if odd else 'twarog']


def wrap(text, font, size, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if pdfmetrics.stringWidth(t, font, size) > width and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    return out + [cur]


def build(path):
    pdfmetrics.registerFont(TTFont('F', find_font()))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c = canvas.Canvas(path, pagesize=(595, 842), invariant=1)
    y = [790]

    def text(x, s, size=9, step=14):
        c.setFont('F', size)
        c.drawString(x, y[0], s)
        y[0] -= step

    def row(cols, step=14):
        c.setFont('F', 9)
        for x, s in cols:
            c.drawString(x, y[0], s)
        y[0] -= step

    def page():
        c.showPage()
        y[0] = 790

    text(60, 'Indywidualny plan żywieniowy', 16, 22)
    text(60, 'Przykładowy jadłospis testowy 2000 kcal', 11, 26)
    for n in range(1, 15):
        if n > 1:
            page()
        text(60, f'DZIEŃ {n}', 14, 24)
        for slot, key in zip(SLOTS, day_plan(n)):
            name, recipe, items = D[key]
            if y[0] < 120 + 40 * len(items):
                page()
            total_k = sum(i[3] for i in items)
            total_g = sum(i[1] for i in items)
            text(60, f'{slot} {total_k} KCAL', 11, 18)
            for ln in wrap(f'{name}: {recipe}', 'F', 9, 470):
                text(60, ln, 9, 13)
            title = f'{name.upper()} - 1 porcja'
            text(max(130, (595 - pdfmetrics.stringWidth(title, 'F', 9)) / 2), title)
            row([(60, 'Produkt'), (335, 'Waga'), (378, 'Miara'), (490, 'Energia')])
            row([(335, '[g]'), (490, '[kcal]')], 18)
            for iname, g, measure, kcal in items:
                lines = wrap(iname, 'F', 9, 240)
                vals = [(335, str(g)), (378, measure), (490, str(kcal))]
                if len(lines) == 1:
                    row([(60, lines[0])] + vals, 18)
                else:                       # długa nazwa: wartości pośrodku komórki
                    top = y[0]
                    for ln in lines:
                        text(60, ln, 9, 11)
                    y[0] = top - 11 * (len(lines) - 1) / 2
                    row(vals, 0)
                    y[0] = top - 11 * len(lines) - 7
            row([(60, 'RAZEM'), (335, str(total_g)), (490, str(total_k))], 24)
    page()
    text(60, 'LISTA ZAKUPÓW', 14)
    c.save()


if __name__ == '__main__':
    from paths import PDF
    build(sys.argv[1] if len(sys.argv) > 1 else PDF)
