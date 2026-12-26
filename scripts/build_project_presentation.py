"""Seminar presentation: original project slides first, then selected seminar slides."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

OUT = Path(r"C:\Users\matja\Downloads\Referat seminaryjny - agent publikacje naukowe.pptx")
OUT_ALT = Path(r"C:\Users\matja\Downloads\Referat seminaryjny - 12 slajdow.pptx")
COPY = Path(r"C:\Users\matja\Projects\sci-pub-agent\docs\Referat seminaryjny - agent publikacje naukowe.pptx")

W, H = Inches(13.333), Inches(7.5)

NAVY = RGBColor(0x14, 0x23, 0x3A)
INK = RGBColor(0x14, 0x23, 0x3A)
MUTED = RGBColor(0x4C, 0x58, 0x69)
SOFT = RGBColor(0x5A, 0x69, 0x7E)
BG = RGBColor(0xF5, 0xF7, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFE)
CARD = RGBColor(0xFF, 0xFF, 0xFE)
LINE = RGBColor(0xC5, 0xCF, 0xD6)
PALE = RGBColor(0xDD, 0xE7, 0xEC)
BLUE = RGBColor(0xC9, 0xD5, 0xE3)
CORAL = RGBColor(0xB0, 0x45, 0x1A)
PEACH = RGBColor(0xE8, 0x83, 0x4F)
GRAPH = RGBColor(0x4A, 0x62, 0x85)
NODE = RGBColor(0x8F, 0xA9, 0xC6)

SERIF = "IBM Plex Serif"
SANS = "IBM Plex Sans"


def set_run(run, text, font, size, color, bold=False):
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        el = rpr.find(qn(f"a:{tag}"))
        if el is None:
            el = rpr.makeelement(qn(f"a:{tag}"), {})
            rpr.append(el)
        el.set("typeface", font)


def add_text(slide, text, x, y, w, h, font, size, color, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    set_run(p.add_run(), text, font, size, color, bold)
    return box


def add_links(slide, links, x, y, w, h, size=11):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    for i, (label, url) in enumerate(links):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(0)
        p.space_after = Pt(1)
        run = p.add_run()
        set_run(run, label, SANS, size, CORAL, True)
        run.hyperlink.address = url
        run.font.underline = True
    return box


def rect(slide, x, y, w, h, fill, line=None, radius=None):
    shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    if radius is not None:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    return s


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def footer(slide, n, total):
    add_text(slide, "Sci-Pub Agent", 0.55, 7.12, 4.2, 0.24, SANS, 11, SOFT)
    add_text(slide, f"{n}  /  {total}", 10.4, 7.12, 2.4, 0.24, SANS, 11, SOFT, align=PP_ALIGN.RIGHT)


def kicker_title(slide, title, subtitle=None):
    add_text(slide, title, 0.55, 0.28, 12.2, 0.48, SERIF, 28, NAVY, bold=True)
    if subtitle:
        add_text(slide, subtitle, 0.55, 0.8, 12.2, 0.3, SANS, 14, MUTED)


def add_lines(slide, lines, x, y, w, h, font, size, color, bold=False, gap=4):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(0)
        p.space_after = Pt(gap)
        set_run(p.add_run(), line, font, size, color, bold)
    return box


def arrow(slide, x1, y1, x2, y2):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = GRAPH
    conn.line.width = Pt(1.5)
    ln = conn.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return conn


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    prs.core_properties.title = "Referat seminaryjny: agent do pytań o publikacje naukowe"
    prs.core_properties.author = "Mateusz Jamroż, Szymon Kiełtyka"

    slides = []

    # 1 title — from the original deck
    s = blank(prs)
    bg(s, NAVY)
    nodes = [
        (10.55, 1.15, 0.16, NODE), (11.55, 0.55, 0.13, NODE), (12.35, 1.35, 0.14, NODE),
        (11.15, 2.15, 0.22, PEACH), (10.35, 3.05, 0.14, NODE), (11.85, 3.25, 0.15, NODE),
        (12.55, 2.45, 0.12, NODE), (10.85, 4.15, 0.13, NODE), (12.15, 4.35, 0.16, NODE),
        (11.35, 5.25, 0.14, NODE), (12.45, 5.85, 0.12, NODE), (10.45, 5.55, 0.13, NODE),
    ]
    edges = [(0, 1), (1, 2), (0, 3), (2, 3), (3, 4), (3, 5), (2, 6), (5, 6), (4, 7), (5, 8), (7, 8), (7, 9), (8, 9), (9, 10), (9, 11), (7, 11)]
    for a, b in edges:
        x1, y1 = nodes[a][0] + nodes[a][2] / 2, nodes[a][1] + nodes[a][2] / 2
        x2, y2 = nodes[b][0] + nodes[b][2] / 2, nodes[b][1] + nodes[b][2] / 2
        conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        conn.line.color.rgb = GRAPH
        conn.line.width = Pt(1.25)
    for x, y, d, col in nodes:
        oval = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
        oval.fill.solid()
        oval.fill.fore_color.rgb = col
        oval.line.fill.background()
    add_text(s, "Agent do odpowiadania na pytania dotyczące trendów i zależności w publikacjach naukowych", 0.7, 1.35, 9.2, 3.3, SERIF, 32, WHITE, bold=True)
    add_text(s, "Mateusz Jamroż, Szymon Kiełtyka", 0.7, 5.45, 8.5, 0.32, SANS, 16, WHITE)
    add_text(s, "Referat seminaryjny  ·  projekt dyplomowy", 0.7, 5.84, 8.5, 0.28, SANS, 14, BLUE)
    notes(s, "Przedstawiamy pracę dyplomową. Kolejność: zakres, cel i uzasadnienie, dane, literatura, rezultaty, architektura, problemy i źródła.")
    slides.append(s)

    # 2 scope
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Ramowy zakres pracy", "Pipeline od wczytania zbioru do odpowiedzi RAG i walidacji.")
    items = [
        ("01", "Ingest i indeks", "Wczytanie JSONL, metadane publikacji i indeks do wyszukiwania."),
        ("02", "Klasyfikacja", "Przypisanie prac do kierunków na podstawie tytułu, abstraktu i słów kluczowych."),
        ("03", "RAG", "Embedding pytania, wyszukiwanie semantyczne i kontekst dla modelu."),
        ("04", "Analityka", "Trendy w latach, ranking kierunków, profil autora i współautorzy."),
        ("05", "Synteza i UI", "Model układa odpowiedź ze źródeł. Streamlit pokazuje tekst, źródła i wykres."),
        ("06", "Walidacja RAG", "Recall@k, MRR, groundedness odpowiedzi i czas."),
    ]
    for i, (n, t, d) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 0.55 + col * 4.2, 1.28 + row * 2.7
        rect(s, x, y, 4.02, 2.5, CARD, LINE, 0.08)
        add_text(s, n, x + 0.22, y + 0.18, 3.58, 0.28, SANS, 13, CORAL, bold=True)
        add_text(s, t, x + 0.22, y + 0.52, 3.58, 0.4, SERIF, 18, NAVY, bold=True)
        add_text(s, d, x + 0.22, y + 1.05, 3.58, 1.2, SANS, 14, MUTED)
    notes(s, "Zakres techniczny: ingest, klasyfikacja, RAG, analityka, synteza w Streamlit i walidacja Recall@k, MRR, groundedness oraz czasu.")
    slides.append(s)

    # 3 goal — from the original deck
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Cel projektu")
    add_text(s, "Problem", 0.55, 1.15, 4.3, 0.28, SANS, 14, NAVY, bold=True)
    add_text(
        s,
        "Wyszukiwarka zwraca listę prac. Żeby poznać trend, dorobek autora albo powiązania tematów, trzeba przeglądać rekordy i liczyć je ręcznie.",
        0.55, 1.48, 4.35, 1.35, SANS, 15, MUTED,
    )
    rect(s, 0.55, 3.05, 4.35, 3.15, NAVY, radius=0.08)
    add_text(s, "Cel", 0.78, 3.25, 3.95, 0.28, SANS, 14, PEACH, bold=True)
    add_text(
        s,
        "Agent konwersacyjny, który odpowiada po polsku i angielsku na pytania o cały zbiór i wskazuje źródła odpowiedzi.",
        0.78, 3.62, 3.95, 2.3, SANS, 16, WHITE,
    )
    add_text(s, "Przykładowe pytanie", 5.2, 1.15, 4.0, 0.28, SANS, 13, SOFT, bold=True)
    add_text(s, "Co dostaje użytkownik", 9.35, 1.15, 3.4, 0.28, SANS, 13, SOFT, bold=True)
    examples = [
        ("„Jakie prace dotyczą mieszania neutrin?”", "Najbliższe treścią prace: tytuł, rok, DOI"),
        ("„Jakie kierunki dominują w 2020 roku?”", "Ranking kierunków z liczbą prac"),
        ("„Jak zmienia się liczba prac z nauk medycznych?”", "Liczba prac w latach: wzrost, spadek lub podobny poziom"),
        ("„Pokaż profil wskazanego autora”", "Publikacje, lata, kierunki i współautorzy"),
    ]
    for i, (q, a) in enumerate(examples):
        y = 1.52 + i * 1.22
        rect(s, 5.15, y, 7.6, 1.12, CARD, LINE, 0.05)
        add_text(s, q, 5.32, y + 0.16, 3.85, 0.8, SANS, 14, NAVY, bold=True)
        add_text(s, a, 9.3, y + 0.16, 3.25, 0.8, SANS, 14, MUTED)
    notes(s, "Problem: wyszukiwarka daje listę, a trend, autor i tematy wymagają ręcznego liczenia. Cel: rozmowa po polsku i angielsku o całym zbiorze, ze źródłami.")
    slides.append(s)

    # 4 justification
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Uzasadnienie wyboru tematu", "Samo wyszukiwanie i sam model językowy nie wystarczają do pytań o zbiór.")
    rect(s, 0.55, 1.2, 12.25, 1.55, NAVY, radius=0.08)
    add_text(s, "Problem", 0.8, 1.36, 11.7, 0.26, SANS, 13, PEACH, bold=True)
    add_text(s, "Wyszukiwarka zwraca ranking rekordów. Pytanie o trend, autora albo kierunek wymaga agregacji danych, a model bez bazy może zmyślić źródła.", 0.8, 1.7, 11.75, 0.85, SANS, 16, WHITE)
    cards = [
        ("Luka RAG", "RAG znajduje publikacje bliskie pytaniu. Nie liczy szeregów czasowych, rankingów ani współautorstwa."),
        ("Inne klasy pytań", "Pytanie o treść to retrieval. Pytanie o liczby to zapytanie do metadanych. Jedna ścieżka nie obsłuży obu."),
        ("Brak jednego agenta", "Bazy bibliometryczne dają wykresy, a systemy QA streszczają prace. Nie ma rozmowy, która łączy RAG, trendy i autorów na jednym zbiorze."),
    ]
    for i, (t, d) in enumerate(cards):
        x = 0.55 + i * 4.2
        rect(s, x, 3.0, 4.02, 2.75, CARD, LINE, 0.08)
        add_text(s, t, x + 0.22, 3.2, 3.58, 0.55, SERIF, 18, NAVY, bold=True)
        add_text(s, d, x + 0.22, 3.85, 3.58, 1.7, SANS, 15, MUTED)
    notes(s, "Uzasadnienie: retrieval nie zastępuje agregacji, model bez bazy zmyśla źródła, a istniejące narzędzia rozdzielają QA od bibliometrii.")
    slides.append(s)

    # 5 dataset — from the original deck
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Zbiór danych")
    add_text(s, "621 515", 0.55, 1.2, 5.3, 0.95, SERIF, 54, CORAL, bold=True)
    add_text(s, "publikacji z RAD-on", 0.55, 2.15, 5.3, 0.3, SANS, 16, MUTED)
    stats = [
        ("3,28 mln", "powiązań publikacja–autor"),
        ("42,1%", "prac ma jednego autora"),
        ("2017", "rok z największą liczbą prac: 59 460"),
        ("PL i EN", "główne języki abstraktów, najwięcej angielskich"),
    ]
    for i, (n, d) in enumerate(stats):
        col, row = i % 2, i // 2
        x, y = 0.55 + col * 2.7, 2.55 + row * 1.45
        add_text(s, n, x, y, 2.5, 0.42, SERIF, 24, NAVY, bold=True)
        add_text(s, d, x, y + 0.46, 2.5, 0.7, SANS, 13, MUTED)
    rect(s, 6.15, 1.2, 6.6, 5.15, CARD, LINE, 0.08)
    add_text(s, "Przykładowy rekord", 6.4, 1.4, 6.15, 0.32, SERIF, 18, NAVY, bold=True)
    add_text(s, "Pole", 6.4, 1.85, 1.7, 0.26, SANS, 12, SOFT, bold=True)
    add_text(s, "Wartość", 8.2, 1.85, 4.25, 0.26, SANS, 12, SOFT, bold=True)
    record = [
        ("Tytuł", "Fixed Points in the Evolution of Neutrino Mixings", False),
        ("Rok", "2000", False),
        ("DOI", "brak", True),
        ("Abstrakt", "1 wersja, po angielsku", False),
        ("Słowa kluczowe", "kody klasyfikacji PACS", False),
        ("Autorzy", "3 osoby, w tym 2 z ORCID", False),
    ]
    for i, (field, value, missing) in enumerate(record):
        y = 2.22 + i * 0.62
        add_text(s, field, 6.4, y, 1.7, 0.5, SANS, 13, MUTED)
        add_text(s, value, 8.2, y, 4.25, 0.5, SANS, 13, CORAL if missing else NAVY, bold=True)
    notes(s, "Zbiór ma 621 515 publikacji. Przykładowy rekord pokazuje tytuł, rok, brak DOI, abstrakt, słowa kluczowe i autorów.")
    slides.append(s)

    # 6 data quality — from the original deck
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Jakość danych i przyjęte rozwiązania")
    add_text(s, "Co zauważyliśmy", 0.55, 1.15, 3.6, 0.28, SANS, 13, SOFT, bold=True)
    add_text(s, "Skala", 4.3, 1.15, 3.3, 0.28, SANS, 13, SOFT, bold=True)
    add_text(s, "Rozwiązanie", 7.7, 1.15, 5.0, 0.28, SANS, 13, SOFT, bold=True)
    quality = [
        ("Brak DOI", "262 507 rekordów (42,2%)", "DOI pokazujemy tylko tam, gdzie jest w rekordzie"),
        ("Brak abstraktu", "601 rekordów (0,1%)", "Wektor powstaje z tytułu i słów kluczowych"),
        ("Rok spoza lat 1900–2026", "161 rekordów, np. −1 i 2916", "Praca zostaje w bazie, ale nie wchodzi do trendów"),
        ("To samo nazwisko, różne ORCID", "3 411 nazw", "Autora rozpoznajemy po ORCID, potem uuid i identyfikatorze z rekordu"),
    ]
    for i, (a, b, c) in enumerate(quality):
        y = 1.55 + i * 1.25
        rect(s, 0.55, y, 12.25, 1.12, CARD, LINE, 0.05)
        add_text(s, a, 0.75, y + 0.28, 3.4, 0.58, SANS, 15, NAVY, bold=True)
        add_text(s, b, 4.3, y + 0.28, 3.2, 0.58, SANS, 15, CORAL, bold=True)
        add_text(s, c, 7.7, y + 0.22, 4.85, 0.7, SANS, 14, MUTED)
    notes(s, "Braki w danych nie blokują pracy: DOI tylko gdy jest, wektor z tytułu i słów kluczowych, złe lata poza trendami, autor po ORCID, uuid i identyfikatorze.")
    slides.append(s)

    # 7 literature
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Przegląd literatury", "Przy każdym wątku jest odnośnik do pracy.")
    rows = [
        ("RAG", "Model bez bazy zmyśla źródła. W RAG najpierw wyszukuje się publikacje, a dopiero potem układa odpowiedź.", [
            ("Walters 2023", "https://doi.org/10.1038/s41598-023-41032-5"),
            ("Asai 2026", "https://doi.org/10.1038/s41586-025-10072-4"),
        ]),
        ("Pytania o liczby", "Pytanie o trendy albo o to, kto publikuje najwięcej, wymaga policzenia rekordów, a nie tylko znalezienia podobnego tekstu.", [
            ("Ly i in. 2026", "https://arxiv.org/abs/2602.09817"),
        ]),
        ("Wyszukiwanie", "Gdy pytanie i abstrakt są w różnych językach, samo dopasowanie słów nie wystarcza.", [
            ("Chen 2024", "https://aclanthology.org/2024.findings-acl.137/"),
            ("Bruch 2023", "https://doi.org/10.1145/3596512"),
        ]),
        ("Kierunki i trendy", "Kierunki badawcze trzeba wyznaczyć ostrożnie. Sam wzrost liczby prac nie oznacza jeszcze zmiany tematyki.", [
            ("Waltman 2012", "https://doi.org/10.1002/asi.22748"),
            ("Bornmann 2022", "https://doi.org/10.1016/j.joi.2022.101253"),
        ]),
        ("Autorzy", "Samo nazwisko nie wystarcza, żeby rozpoznać autora i połączyć jego prace.", [
            ("Kim 2021", "https://doi.org/10.1007/s11192-020-03795-2"),
        ]),
    ]
    for i, (a, b, links) in enumerate(rows):
        y = 1.22 + i * 1.08
        rect(s, 0.55, y, 12.25, 0.98, CARD, LINE, 0.05)
        add_text(s, a, 0.72, y + 0.12, 3.15, 0.74, SANS, 14, NAVY, bold=True)
        add_text(s, b, 3.95, y + 0.12, 5.35, 0.74, SANS, 13, MUTED)
        add_links(s, links, 9.45, y + 0.16, 3.15, 0.7, 12)
    notes(s, "Literatura mówi, że odpowiedź ma opierać się na źródłach, liczby trzeba policzyć, a trendy i autorów trzeba traktować ostrożnie.")
    slides.append(s)

    # 8 existing solutions
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Istniejące rozwiązania", "Każde narzędzie rozwiązuje część problemu.")
    add_text(s, "Rozwiązanie", 0.7, 1.18, 2.3, 0.28, SANS, 12, SOFT, bold=True)
    add_text(s, "Dobre strony", 3.15, 1.18, 4.5, 0.28, SANS, 12, SOFT, bold=True)
    add_text(s, "Słabe strony", 7.8, 1.18, 4.7, 0.28, SANS, 12, SOFT, bold=True)
    rows = [
        ("Model bez bazy", "Szybka odpowiedź zwykłym zdaniem.", "Może zmyślić źródła."),
        ("Systemy do treści prac", "Streszczają publikacje i podają cytowania.", "Odpowiadają o treści prac, bez rozmowy o całym zbiorze."),
        ("Narzędzia do przeglądu", "Zestawiają prace i pomagają w przeglądzie literatury.", "Nie prowadzą rozmowy o lokalnym korpusie."),
        ("Bazy bibliometryczne", "Pokazują liczbę publikacji w latach, autorów i dziedziny.", "To analiza po wyszukiwaniu, bez rozmowy."),
        ("Portale z danymi", "Dają dostęp do rekordów i gotowych raportów.", "Nie odpowiadają na dowolne pytanie użytkownika."),
        ("Nasz agent", "Łączy rozmowę, treść, trendy i autorów.", "Część modułów jest jeszcze w budowie."),
    ]
    for i, (a, b, c) in enumerate(rows):
        y = 1.52 + i * 0.86
        fill = PALE if i == 5 else CARD
        rect(s, 0.55, y, 12.25, 0.78, fill, LINE, 0.04)
        add_text(s, a, 0.7, y + 0.18, 2.35, 0.46, SANS, 13, NAVY, bold=True)
        add_text(s, b, 3.15, y + 0.12, 4.5, 0.56, SANS, 12, MUTED)
        add_text(s, c, 7.8, y + 0.12, 4.8, 0.56, SANS, 12, MUTED)
    notes(s, "Porównujemy model bez bazy, systemy do treści, narzędzia przeglądu, bazy bibliometryczne i portale. Luka to rozmowa o treści, trendach i autorach na jednym zbiorze.")
    slides.append(s)

    # 9 results
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Osiągnięte i planowane rezultaty", "Co już działa i czym sprawdzimy jakość.")
    rect(s, 0.55, 1.22, 6.0, 5.55, CARD, LINE, 0.08)
    add_text(s, "Osiągnięte", 0.78, 1.4, 5.55, 0.36, SERIF, 20, NAVY, bold=True)
    done = [
        "Zbiór jest wczytany: tytuł, rok, abstrakt i autorzy.",
        "Publikacje są przygotowane do wyszukiwania semantycznego.",
        "Pytanie o treść zwraca prace i źródła odpowiedzi.",
        "Da się zapytać o lata, profil autora i współautorów.",
        "Rozmowa działa w oknie, po polsku i po angielsku.",
        "Dopytanie może odwołać się do wcześniejszej pracy albo osoby.",
    ]
    for i, text in enumerate(done):
        y = 1.95 + i * 0.75
        add_text(s, f"{i + 1:02d}", 0.78, y, 0.5, 0.4, SANS, 14, CORAL, bold=True)
        add_text(s, text, 1.35, y, 4.95, 0.65, SANS, 14, MUTED)
    rect(s, 6.75, 1.22, 6.05, 5.55, CARD, LINE, 0.08)
    add_text(s, "Planowane", 6.98, 1.4, 5.6, 0.36, SERIF, 20, NAVY, bold=True)
    plans = [
        "Recall@k i MRR: czy właściwa praca jest wysoko na liście.",
        "Groundedness: czy odpowiedź trzyma się źródeł.",
        "Klasyfikacja: czy kierunek zgadza się z treścią, a nazwa jest czytelna.",
        "Trendy i autorzy: czy liczby, lata i osoby zgadzają się ze zbiorem.",
        "Trend tematyczny: zmiana tematyki w obrębie dziedziny.",
        "Czas odpowiedzi na tyle krótki, żeby dało się rozmawiać.",
    ]
    for i, text in enumerate(plans):
        y = 1.95 + i * 0.75
        add_text(s, f"{i + 1:02d}", 6.98, y, 0.5, 0.4, SANS, 14, CORAL, bold=True)
        add_text(s, text, 7.55, y, 5.0, 0.65, SANS, 14, MUTED)
    notes(s, "Mamy dane, wyszukiwanie, pierwsze zestawienia i rozmowę. Jakość sprawdzimy Recall@k, MRR, groundedness, klasyfikacją, zgodnością zestawień i czasem.")
    slides.append(s)

    # 10 architecture — original diagram, without unsettled details
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Architektura systemu")
    labels = [
        (1.28, "Rozmowa", "użytkownik końcowy"),
        (2.62, "Narzędzia agenta", "liczą i szukają"),
        (3.96, "Bazy lokalne", "gotowe przed rozmową"),
        (5.28, "Przygotowanie", "jednorazowo"),
    ]
    for y, t, d in labels:
        add_text(s, t, 0.45, y, 2.15, 0.28, SANS, 13, NAVY, bold=True)
        add_text(s, d, 0.45, y + 0.28, 2.15, 0.4, SANS, 12, MUTED)

    def box(x, y, w, h, title, desc, fill=CARD, title_color=NAVY, desc_color=MUTED):
        rect(s, x, y, w, h, fill, LINE if fill == CARD else None, 0.06)
        add_text(s, title, x + 0.12, y + 0.1, w - 0.24, 0.28, SANS, 13, title_color, bold=True)
        add_text(s, desc, x + 0.12, y + 0.4, w - 0.24, h - 0.5, SANS, 12, desc_color)

    box(2.7, 1.18, 2.85, 0.95, "Interfejs rozmowy", "Streamlit, połączony przez FastAPI")
    box(5.85, 1.18, 3.15, 0.95, "Agent", "składa odpowiedź ze źródłami", NAVY, WHITE, BLUE)
    box(9.3, 1.18, 3.5, 0.95, "Model językowy", "układa odpowiedź i dopytania")
    box(2.7, 2.52, 4.7, 0.95, "Wyszukiwanie", "publikacje bliskie treści pytania")
    box(7.7, 2.52, 5.1, 0.95, "Zestawienia", "trendy, ranking kierunków, autorzy i współautorzy")
    box(2.7, 3.86, 3.15, 0.95, "Chroma", "jeden wektor na publikację, 1024 wymiary", PALE)
    box(6.15, 3.86, 6.65, 0.95, "SQLite", "publikacje, autorzy, kierunki i indeks słów", PALE)
    box(2.7, 5.2, 2.85, 0.95, "Wektory BGE-M3", "z tytułu, abstraktu i słów kluczowych")
    box(5.85, 5.2, 3.15, 0.95, "Plik JSONL", "wczytanie 621 515 publikacji")
    box(9.3, 5.2, 3.5, 0.95, "Klasyfikacja", "przypisanie publikacji do kierunków")

    arrow(s, 5.55, 1.65, 5.85, 1.65)
    arrow(s, 9.0, 1.65, 9.3, 1.65)
    arrow(s, 7.4, 2.13, 7.4, 2.52)
    arrow(s, 5.05, 3.47, 5.05, 3.86)
    arrow(s, 10.25, 3.47, 10.25, 3.86)
    arrow(s, 4.12, 5.2, 4.12, 4.81)
    arrow(s, 7.4, 5.2, 7.4, 4.81)
    arrow(s, 11.05, 5.2, 11.05, 4.81)
    notes(s, "Architektura: rozmowa w Streamlit, agent składa odpowiedź ze źródłami, wyszukiwanie i zestawienia korzystają z Chroma i SQLite. Zbiór przygotowujemy raz: wektory, JSONL i klasyfikacja.")
    slides.append(s)

    # 11 problems and future
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Problemy i przyszły rozwój", "Co może pójść źle i co chcemy zrobić dalej.")
    rect(s, 0.55, 1.22, 6.0, 5.55, CARD, LINE, 0.08)
    add_text(s, "Przewidywane problemy", 0.78, 1.4, 5.55, 0.36, SERIF, 20, NAVY, bold=True)
    probs = [
        "Model może odejść od kontekstu albo oprzeć się na złej pracy.",
        "Zły kierunek psuje ranking i trend.",
        "Niejasna nazwa kierunku utrudnia pytanie o temat.",
        "Niepełny rekord daje uboższą odpowiedź.",
        "Pytanie i publikacja mogą być w różnych językach.",
        "Zbyt długa odpowiedź utrudnia rozmowę.",
    ]
    for i, text in enumerate(probs):
        y = 1.95 + i * 0.75
        add_text(s, f"{i + 1:02d}", 0.78, y, 0.5, 0.4, SANS, 14, CORAL, bold=True)
        add_text(s, text, 1.35, y, 4.95, 0.65, SANS, 14, MUTED)
    rect(s, 6.75, 1.22, 6.05, 5.55, CARD, LINE, 0.08)
    add_text(s, "Dalszy rozwój", 6.98, 1.4, 5.6, 0.36, SERIF, 20, NAVY, bold=True)
    ideas = [
        "Lepiej łączyć prace tej samej osoby i szukać wśród jej publikacji.",
        "Podnieść Recall@k, żeby właściwa praca była wysoko.",
        "Dopracować podział publikacji i nazwy kierunków.",
        "Dobrać model pod groundedness i czas rozmowy.",
        "Pokazywać zmianę tematyki w obrębie dziedziny.",
        "Poza zakresem: konta, wdrożenie produkcyjne i pełne teksty.",
    ]
    for i, text in enumerate(ideas):
        y = 1.95 + i * 0.75
        add_text(s, f"{i + 1:02d}", 6.98, y, 0.5, 0.4, SANS, 14, CORAL, bold=True)
        add_text(s, text, 7.55, y, 5.0, 0.65, SANS, 14, MUTED)
    notes(s, "Problemy: groundedness, kierunki, nazwy, dane, język i czas. Dalej: autorzy, wyszukiwanie, kierunki, model i trendy. Poza zakresem konta, produkcja i pełne teksty.")
    slides.append(s)

    # 12 sources
    s = blank(prs)
    bg(s, BG)
    kicker_title(s, "Źródła", "Prace z przeglądu, narzędzia i czas na pytania.")
    left = [
        ("Walters i Wilder, 2023", "https://doi.org/10.1038/s41598-023-41032-5"),
        ("Asai i in., OpenScholar, 2026", "https://doi.org/10.1038/s41586-025-10072-4"),
        ("Ly i in., AnalyticsGPT, 2026", "https://arxiv.org/abs/2602.09817"),
        ("Chen i in., BGE-M3, 2024", "https://aclanthology.org/2024.findings-acl.137/"),
        ("Bruch, Gai, Ingber, 2023", "https://doi.org/10.1145/3596512"),
        ("Waltman i van Eck, 2012", "https://doi.org/10.1002/asi.22748"),
        ("Kim i Owen-Smith, 2021", "https://doi.org/10.1007/s11192-020-03795-2"),
        ("Bornmann i Haunschild, 2022", "https://doi.org/10.1016/j.joi.2022.101253"),
    ]
    right = [
        ("PaperQA2", "https://github.com/Future-House/paper-qa"),
        ("OpenScholar", "https://github.com/AkariAsai/OpenScholar"),
        ("SQuAI", "https://arxiv.org/abs/2510.15682"),
        ("SciRAG", "https://github.com/yale-nlp/SciRAG"),
        ("Elicit", "https://elicit.com"),
        ("Consensus", "https://consensus.app"),
        ("Scopus", "https://www.scopus.com"),
        ("Dimensions", "https://www.dimensions.ai"),
        ("RAD-on", "https://radon.nauka.gov.pl"),
    ]
    add_text(s, "Przegląd literatury", 0.55, 1.16, 6.1, 0.26, SANS, 12, CORAL, bold=True)
    add_text(s, "Systemy i dane", 6.9, 1.16, 5.9, 0.26, SANS, 12, CORAL, bold=True)
    for i, (label, url) in enumerate(left):
        y = 1.48 + i * 0.66
        add_links(s, [(label, url)], 0.55, y, 6.1, 0.26, 13)
        add_text(s, url.replace("https://", ""), 0.55, y + 0.26, 6.1, 0.24, SANS, 11, MUTED)
    for i, (label, url) in enumerate(right):
        y = 1.48 + i * 0.58
        add_links(s, [(label, url)], 6.9, y, 5.9, 0.24, 13)
        add_text(s, url.replace("https://", ""), 6.9, y + 0.24, 5.9, 0.22, SANS, 11, MUTED)
    notes(s, "Na pytania z sali można otworzyć odnośnik do źródła. Zostawiamy czas na pytania.")
    slides.append(s)

    total = len(slides)
    if total != 12:
        raise SystemExit(f"expected 12 slides, got {total}")
    for i, sl in enumerate(slides, start=1):
        if i != 1:
            footer(sl, i, total)

    COPY.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(COPY)
        print(f"saved {COPY}")
    except PermissionError:
        copy_alt = COPY.with_name("Referat seminaryjny - 12 slajdow.pptx")
        prs.save(copy_alt)
        print(f"locked {COPY}")
        print(f"saved {copy_alt}")
    try:
        prs.save(OUT)
        print(f"saved {OUT}")
    except PermissionError:
        print(f"locked {OUT}")
        prs.save(OUT_ALT)
        print(f"saved {OUT_ALT}")
    print(f"slides {total}")


if __name__ == "__main__":
    build()
