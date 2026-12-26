"""Zwykły dokument PDF: co mówić na referacie, zbiór, metryki, wyniki."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import black, HexColor
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Referat seminaryjny - co mowic.pdf"

pdfmetrics.registerFont(TTFont("Calibri", r"C:\Windows\Fonts\calibri.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-Bold", r"C:\Windows\Fonts\calibrib.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-Italic", r"C:\Windows\Fonts\calibrii.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-BoldItalic", r"C:\Windows\Fonts\calibriz.ttf"))

INK = black
LINE = HexColor("#000000")
HEAD = HexColor("#D9D9D9")


def style(name, **kw):
    base = dict(
        fontName="Calibri",
        fontSize=12,
        leading=16,
        textColor=INK,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
    )
    base.update(kw)
    return ParagraphStyle(name, **base)


STY = {
    "title": style("title", fontName="Calibri-Bold", fontSize=16, leading=20, alignment=TA_LEFT, spaceAfter=6),
    "subtitle": style("subtitle", fontSize=12, leading=16, alignment=TA_LEFT, spaceAfter=4),
    "h1": style("h1", fontName="Calibri-Bold", fontSize=14, leading=18, alignment=TA_LEFT, spaceBefore=14, spaceAfter=8),
    "h2": style("h2", fontName="Calibri-Bold", fontSize=12, leading=16, alignment=TA_LEFT, spaceBefore=10, spaceAfter=6),
    "body": style("body"),
    "say": style("say", leftIndent=0, spaceAfter=8),
    "th": style("th", fontName="Calibri-Bold", fontSize=10, leading=13, alignment=TA_LEFT, spaceAfter=0),
    "td": style("td", fontSize=10, leading=13, alignment=TA_LEFT, spaceAfter=0),
}


def P(text, kind="body"):
    return Paragraph(text, STY[kind])


def bullets(items):
    return ListFlowable(
        [ListItem(P(item), leftIndent=12) for item in items],
        bulletType="bullet",
        start="-",
        leftIndent=18,
        bulletFontName="Calibri",
        bulletFontSize=12,
        spaceBefore=0,
        spaceAfter=8,
    )


def table(headers, rows, widths):
    data = [[P(h, "th") for h in headers]]
    for row in rows:
        data.append([P(str(cell), "td") for cell in row])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), HEAD),
                ("GRID", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Calibri", 10)
    canvas.drawCentredString(A4[0] / 2, 1.2 * cm, str(doc.page))
    canvas.restoreState()


def build():
    story = []
    w = A4[0] - 5 * cm

    story.append(P("Co mówić na referacie seminaryjnym", "title"))
    story.append(P("Agent do odpowiadania na pytania dotyczące trendów i zależności w publikacjach naukowych", "subtitle"))
    story.append(P("Mateusz Jamroż, Szymon Kiełtyka", "subtitle"))
    story.append(Spacer(1, 6))
    story.append(
        P(
            "Ten dokument jest tekstem do przygotowania referatu. Najpierw jest wyjaśnienie zbioru, RAG, architektury, nazw z wyszukiwania i metryk. Potem jest tekst do każdego slajdu. Na sali wystarczy mówić akapity oznaczone jako „Mówimy”. Reszta jest po to, żeby dało się odpowiedzieć na pytania."
        )
    )
    story.append(
        P(
            "Prezentacja ma teraz 12 slajdów. Dokładamy slajd z wynikami wyszukiwania. W tym dokumencie stoi on po architekturze. Jeśli wstawisz go w inne miejsce, przesuń tylko kolejność mówienia. Liczby na tym slajdzie to aktualny pomiar: BM25, wektory i połączenie RRF."
        )
    )

    story.append(P("1. Plan czasu", "h1"))
    story.append(
        P(
            "Referat ma zmieścić się w około 15 minutach. Poniższy podział zakłada, że slajd z wynikami jest już w prezentacji."
        )
    )
    story.append(
        table(
            ["Slajd", "Temat", "Czas"],
            [
                ["1", "Tytuł", "ok. 20 s"],
                ["2", "Ramowy zakres pracy", "ok. 1 min"],
                ["3", "Cel projektu", "ok. 1 min"],
                ["4", "Uzasadnienie wyboru tematu", "ok. 1 min"],
                ["5", "Zbiór danych", "ok. 1 min 20 s"],
                ["6", "Jakość danych", "ok. 1 min"],
                ["7", "Istniejące rozwiązania", "ok. 1 min 20 s"],
                ["8", "Architektura systemu", "ok. 2 min 30 s"],
                ["9", "Wyniki wyszukiwania", "ok. 1 min 30 s"],
                ["10", "Osiągnięte i planowane rezultaty", "ok. 1 min 10 s"],
                ["11", "Problemy i przyszły rozwój", "ok. 1 min"],
                ["12", "Źródła", "ok. 20 s"],
                ["13", "Zrzuty działającego systemu", "ok. 1 min 10 s"],
            ],
            [2.2 * cm, 10.3 * cm, 3.5 * cm],
        )
    )
    story.append(Spacer(1, 8))
    story.append(
        P(
            "W obecnej prezentacji stopka nadal pokazuje stare numery, na przykład 8/13. Nie trzeba tego komentować. Po slajdzie ze źródłami jest jeszcze slajd ze zrzutami ekranu."
        )
    )

    story.append(P("2. Co jest w zbiorze danych", "h1"))
    story.append(
        P(
            "Zbiór pochodzi z RAD-on i jest zapisany w jednym pliku JSONL. JSONL oznacza, że każda linia pliku jest jedną publikacją. W zbiorze jest 621 515 publikacji. Każda publikacja ma ten sam zestaw pól. Część pól jest zawsze wypełniona, a część może być pusta. Poniżej jest każde pole i to, po co go używamy."
        )
    )

    story.append(P("2.1. objectId", "h2"))
    story.append(
        P(
            "objectId to identyfikator publikacji w RAD-on. Jest unikalny i nie powtarza się między rekordami. W naszej bazie jest kluczem publikacji. Dzięki niemu wyszukiwanie wektorowe, wyszukiwanie słowne i metadane wskazują tę samą pracę. Przykład z rekordu o neutrinach: 5e70f50b46e0fb0001b28936. Użytkownikowi tego numeru zwykle nie pokazujemy. Pokazujemy tytuł, rok i DOI."
        )
    )

    story.append(P("2.2. title", "h2"))
    story.append(
        P(
            "title to tytuł publikacji. Ma go każda z 621 515 prac. Tytuł wchodzi do wektora, do indeksu słów i do odpowiedzi. Przykład: Fixed Points in the Evolution of Neutrino Mixings. Tytuł może być po angielsku nawet wtedy, gdy pytanie pada po polsku. Dlatego samo wyszukiwanie po słowach nie wystarcza."
        )
    )

    story.append(P("2.3. year", "h2"))
    story.append(
        P(
            "year to rok publikacji. Jest w każdym rekordzie. W całym pliku najmniejsza wartość to -1, a największa 2916. Do trendów bierzemy tylko lata od 1900 do 2026. Rekordów z rokiem spoza tego zakresu jest 161. Taka praca zostaje w bazie i może zostać wyszukana, ale nie wchodzi do wykresu liczby prac w latach. Najwięcej publikacji jest z roku 2017: 59 460."
        )
    )

    story.append(P("2.4. doi", "h2"))
    story.append(
        P(
            "DOI, czyli Digital Object Identifier, to stały numer publikacji nadawany przez wydawcę. Wygląda na przykład tak: 10.1000/xyz. Po DOI da się otworzyć stronę pracy. DOI nie jest tym samym co objectId. objectId jest numerem rekordu w RAD-on. DOI jest numerem samej publikacji w obiegu naukowym."
        )
    )
    story.append(
        P(
            "W zbiorze DOI ma 359 008 publikacji, czyli 57,8 procent. W 262 507 rekordach DOI nie ma, czyli w 42,2 procent. Przykładowa praca o neutrinach DOI nie ma. Dlatego w odpowiedzi pokazujemy DOI tylko wtedy, gdy jest w rekordzie. Nie dopisujemy go z zewnątrz i nie zgadujemy."
        )
    )

    story.append(P("2.5. abstracts", "h2"))
    story.append(
        P(
            "abstracts to lista abstraktów. Abstrakt to krótkie streszczenie pracy. Każdy abstrakt ma dwa pola: languageCode, czyli język, oraz content, czyli treść. Jedna publikacja może mieć kilka abstraktów, na przykład po angielsku i po polsku."
        )
    )
    story.append(
        P(
            "Abstrakt angielski ma 547 325 publikacji. Abstrakt polski ma 235 305 publikacji. Obie wersje naraz ma 164 633 publikacje. Są też mniejsze grupy, między innymi rosyjski i ukraiński. Abstraktu nie ma w 601 rekordach. Wtedy wektor powstaje z tytułu i słów kluczowych."
        )
    )
    story.append(
        P(
            "Do bazy SQLite i do wyszukiwania zapisujemy jedną wersję abstraktu. Najpierw bierzemy angielską, a jeśli jej nie ma, pierwszą niepustą. Abstrakt wchodzi do wektora, do indeksu słów i do tekstu, który dostaje model. Model ma streścić abstrakt własnymi zdaniami. Nie ma wklejać go w całości."
        )
    )

    story.append(P("2.6. keywords", "h2"))
    story.append(
        P(
            "keywords to słowa kluczowe. Każda grupa ma languageCode i listę słów. Słowa kluczowe ma każda publikacja w zbiorze. Czasem są to zwykłe hasła, na przykład nazwa rzeki albo metody. Czasem są to kody klasyfikacji, na przykład PACS w pracy o neutrinach. PACS to Physical Astronomy Classification Scheme, czyli schemat kodów z fizyki i astronomii. Kod 14.60.Pq nie mówi użytkownikowi wiele, ale nadal jest częścią rekordu i wchodzi do wyszukiwania słownego."
        )
    )
    story.append(
        P(
            "Słowa kluczowe po angielsku występują w 540 488 grupach, a po polsku w 288 422 grupach. Jedna publikacja może mieć obie wersje. Do bazy zapisujemy jedną listę, najpierw angielską."
        )
    )

    story.append(P("2.7. authors", "h2"))
    story.append(
        P(
            "authors to lista autorów publikacji. Każda publikacja w zbiorze ma co najmniej jednego autora. Jeden wpis autora na jednej publikacji to powiązanie publikacja-autor. W bazie jest 3 278 271 takich powiązań, czyli 3,28 mln. 42,1 procent prac ma jednego autora."
        )
    )
    story.append(P("Każdy autor w rekordzie ma kilka pól.", "body"))
    story.append(
        bullets(
            [
                "name i lastName to imię i nazwisko. Przykład: Stefan Pokorski. Samo nazwisko nie wystarcza do rozpoznania osoby, bo dwie różne osoby mogą nazywać się tak samo.",
                "orcidId to ORCID, czyli Open Researcher and Contributor ID. To stały numer naukowca, zapisany jako cztery grupy cyfr, na przykład 0000-0002-3750-1330. ORCID ma odróżniać osoby niezależnie od zapisu nazwiska. W zbiorze ORCID jest przy 882 300 wpisach autorów, czyli przy 26,9 procent. W bazie jest 88 055 różnych numerów ORCID.",
                "uuid to wewnętrzny identyfikator osoby w danych RAD-on. Jest przy 1 056 978 wpisach autorów, czyli przy 32,2 procent. Używamy go wtedy, gdy nie ma ORCID.",
                "objectId przy autorze to identyfikator tego wpisu autora w RAD-on. Jest przy każdym wpisie.",
                "documentHash to identyfikator konkretnego wystąpienia autora w danym dokumencie. Też jest przy każdym wpisie. Nie pokazujemy go w odpowiedzi.",
            ]
        )
    )
    story.append(
        P(
            "Autora rozpoznajemy w tej kolejności: najpierw ORCID, potem uuid, a na końcu identyfikator z rekordu. Na slajdzie o jakości danych jest 3 411 nazw, które występują przy więcej niż jednym ORCID. Przy ponownym liczeniu na pliku źródłowym, po złożeniu wielkości liter i spacji, wyszło 3 417. Różnica wynika z zapisu nazwiska. Wniosek jest ten sam: kilka tysięcy takich nazw, więc nie wolno scalać osób po samym imieniu i nazwisku."
        )
    )
    story.append(
        P(
            "W przykładowej pracy o neutrinach jest trzech autorów. Wojciech Królikowski nie ma ORCID. Piotr Chankowski ma ORCID 0000-0002-8897-3426. Stefan Pokorski ma ORCID 0000-0002-3750-1330. Dlatego na slajdzie jest napisane: 3 osoby, w tym 2 z ORCID."
        )
    )

    story.append(P("2.8. openAccess", "h2"))
    story.append(
        P(
            "openAccess to informacja o otwartym dostępie. W 244 720 rekordach to pole jest wypełnione, a w pozostałych jest puste. Gdy jest wypełnione, zawiera między innymi tryb dostępu, wersję tekstu, licencję i datę udostępnienia. Przykład z jednej pracy: mode OPEN_JOURNAL, textVersion FINAL_PUBLISHED, license CC_BY. To pole nie jest prostą odpowiedzią tak albo nie i nie używamy go do odpowiedzi agenta. Wyszukiwanie i zestawienia opierają się na tytule, roku, abstrakcie, słowach kluczowych, DOI i autorach."
        )
    )

    story.append(P("2.9. Pola, które dokładamy sami", "h2"))
    story.append(
        P(
            "W pliku z RAD-on nie ma naszej etykiety dziedziny ani wektora. Te rzeczy liczymy sami i zapisujemy obok rekordu."
        )
    )
    story.append(
        bullets(
            [
                "Wektor BGE-M3. Z tytułu, abstraktu i słów kluczowych model BAAI/bge-m3 robi jeden wektor o 1024 liczbach. Ten wektor trafia do bazy Chroma.",
                "Dziedzina. Klasyfikator przypisuje pracę do jednej z sześciu dziedzin albo zostawia ją bez etykiety, gdy decyzja jest niepewna. Etykietę ma 514 628 publikacji. Bez etykiety zostaje 106 887 prac. Taka praca nadal jest w wyszukiwaniu.",
                "Indeks słów. W SQLite jest indeks tytułu, słów kluczowych i abstraktu. Dzięki niemu da się znaleźć pracę po słowach z pytania.",
            ]
        )
    )
    story.append(
        table(
            ["Dziedzina", "Liczba prac"],
            [
                ["nauki społeczne", "134 662"],
                ["nauki ścisłe i przyrodnicze", "113 600"],
                ["nauki humanistyczne", "92 783"],
                ["nauki medyczne i o zdrowiu", "75 786"],
                ["nauki inżynieryjno-techniczne", "70 193"],
                ["nauki rolnicze", "27 604"],
                ["bez przypisanej dziedziny", "106 887"],
            ],
            [10.5 * cm, 5.5 * cm],
        )
    )
    story.append(Spacer(1, 8))

    story.append(P("2.10. Przykładowy rekord ze slajdu", "h2"))
    story.append(
        P(
            "Na slajdzie ze zbiorem jest praca Fixed Points in the Evolution of Neutrino Mixings. Rok to 2000. DOI nie ma. Abstrakt jest jeden, po angielsku. Słowa kluczowe są kodami PACS. Autorów jest trzech, w tym dwóch z ORCID. Ten rekord dobrze pokazuje, że zbiór da się wyszukiwać nawet wtedy, gdy brakuje DOI."
        )
    )

    story.append(P("3. Jak działa RAG", "h1"))
    story.append(
        P(
            "RAG oznacza retrieval-augmented generation, czyli najpierw wyszukanie, potem odpowiedź. Model językowy nie dostaje całego zbioru. Dostaje kilka konkretnych publikacji albo gotowe liczby z bazy. Dopiero z tego układa zdania. Jeśli pracy nie ma w wyniku wyszukiwania, model jej nie opisze."
        )
    )
    story.append(P("Przy pytaniu o treść dzieje się to tak:", "body"))
    story.append(
        bullets(
            [
                "Użytkownik pisze pytanie w Streamlit. Streamlit wysyła je przez FastAPI do agenta.",
                "Agent rozpoznaje rodzaj pytania: treść prac, trend, autor, współautorzy albo osoby publikujące w danej dziedzinie. Przy dopytaniu, na przykład „a kto to napisał?”, model najpierw przepisuje pytanie na samodzielne zdanie.",
                "Pytanie o treść idzie dwiema drogami. Pierwsza jest znaczeniowa: BGE-M3 zamienia pytanie na wektor i Chroma znajduje publikacje o najbliższym wektorze. Druga jest słowna: SQLite szuka słów z pytania w tytule, słowach kluczowych i abstrakcie, a kolejność ustala BM25.",
                "Z każdej drogi bierzemy 24 kandydatów. Listy łączymy metodą RRF. Praca dostaje punkty za miejsce na każdej liście: 1 / (60 + miejsce). Praca wysoko na obu listach wychodzi wyżej niż praca, która wygrała tylko jedną drogę.",
                "Przy pytaniu o treść system przewiduje dziedzinę pytania i ustawia najpierw prace z tej dziedziny.",
                "Do odpowiedzi bierzemy co najmniej 5 publikacji. Z bazy dociągamy abstrakt, autorów, rok i DOI, jeśli DOI jest.",
                "Model Qwen3.8 27B dostaje jedną publikację naraz. Ma napisać, o czym jest praca i jak wiąże się z pytaniem. Ma streścić własnymi zdaniami i nie dopisywać faktów spoza przekazanego fragmentu.",
                "Agent skleja opisy w jedną odpowiedź. W oknie widać tekst i źródła.",
            ]
        )
    )
    story.append(
        P(
            "Dwie drogi wyszukiwania są potrzebne, bo łapią inne pytania. Słowa dobrze działają, gdy pytanie powtarza język rekordu. Wektory dobrze działają, gdy pytanie jest po polsku, a tytuł i abstrakt po angielsku. Połączenie obu list daje wyższy Recall niż każda droga osobno."
        )
    )
    story.append(
        P(
            "Przy pytaniu o trend, ranking dziedzin, profil autora albo współautorów model nie liczy tych rzeczy sam. Agent woła zestawienie z SQLite i dopiero gotowe liczby albo listę osób oddaje do odpowiedzi."
        )
    )
    story.append(
        P(
            "W kodzie jest jeszcze reranker BAAI/bge-reranker-v2-m3. Może przestawić kolejność już znalezionych prac. W zwykłej rozmowie agent prosi o 5 publikacji i wtedy reranker jest pomijany, bo na procesorze trwa kilka sekund. Na slajdzie z wynikami pokazujemy aktualny pomiar trzech sposobów: BM25, wektory i połączenie RRF."
        )
    )

    story.append(P("4. Architektura i jak działa system", "h1"))
    story.append(
        P(
            "Slajd z architekturą ma cztery pasy: rozmowa, narzędzia agenta, bazy lokalne i przygotowanie jednorazowe. Strzałka pokazuje kierunek przepływu. Poniżej jest to samo, tylko dokładniej, żeby dało się opowiedzieć slajd i odpowiedzieć na pytania."
        )
    )

    story.append(P("4.1. Co jest czym", "h2"))
    story.append(
        bullets(
            [
                "Streamlit to okno rozmowy. Użytkownik tu pisze pytanie i tu widzi odpowiedź, źródła i wykres. Streamlit sam nie szuka publikacji.",
                "FastAPI to pośrednik. Przyjmuje pytanie z okna i oddaje je agentowi. Potem zwraca odpowiedź z powrotem do okna.",
                "Agent to kierownik rozmowy. Rozpoznaje, o co chodzi w pytaniu, woła właściwe narzędzie, zbiera wynik i składa odpowiedź ze źródłami.",
                "Model językowy to Qwen3.8 27B. Układa zdania i przy dopytaniu pomaga przepisać pytanie. Nie jest źródłem faktów o zbiorze. W prototypie działa poza komputerem z oknem, na osobnej maszynie, i jest dostępny przez tunel.",
                "Wyszukiwanie znajduje publikacje bliskie treści pytania. Czyta Chroma i SQLite.",
                "Zestawienia liczą trendy, ranking dziedzin, profil autora i współautorów. Czytają SQLite.",
                "Chroma trzyma wektory. Jedna publikacja ma jeden wektor o 1024 liczbach.",
                "SQLite trzyma publikacje, autorów, dziedziny i indeks słów.",
                "BGE-M3 robi wektory z tytułu, abstraktu i słów kluczowych.",
                "JSONL to plik wejściowy z 621 515 publikacjami.",
                "Klasyfikacja przypisuje publikację do jednej z sześciu dziedzin albo zostawia ją bez etykiety.",
            ]
        )
    )

    story.append(P("4.2. Co dzieje się raz, przed rozmową", "h2"))
    story.append(
        P(
            "Zanim ktokolwiek zada pytanie, zbiór trzeba przygotować. To nie dzieje się przy każdym pytaniu."
        )
    )
    story.append(
        bullets(
            [
                "Plik JSONL jest wczytywany rekord po rekordzie. Każda publikacja dostaje tytuł, rok, DOI, abstrakt, słowa kluczowe i autorów.",
                "Te rekordy trafiają do SQLite. Tam są też powiązania publikacja-autor. Autor jest rozpoznawany najpierw po ORCID, potem po uuid, a na końcu po identyfikatorze z rekordu.",
                "Z tytułu, słów kluczowych i abstraktu SQLite buduje indeks słów FTS5. Z tego indeksu korzysta BM25.",
                "Z tego samego tekstu BGE-M3 liczy jeden wektor na publikację. Wektory trafiają do Chroma.",
                "Klasyfikator dostaje te wektory i przypisuje dziedzinę. Etykieta wraca do SQLite. Bez etykiety zostają prace, przy których model nie jest wystarczająco pewny.",
            ]
        )
    )
    story.append(
        P(
            "Po tym przygotowaniu rozmowa korzysta już tylko z gotowych baz. Nie liczy wektorów całego zbioru od nowa przy każdym pytaniu. Liczy tylko wektor bieżącego pytania."
        )
    )

    story.append(P("4.3. Co robi agent przy pytaniu", "h2"))
    story.append(
        P(
            "Agent nie odpowiada od razu z pamięci modelu. Najpierw ustala rodzaj pytania. Rodzajów jest kilka:"
        )
    )
    story.append(
        bullets(
            [
                "semantic, czyli pytanie o treść prac, na przykład „jakie publikacje dotyczą mieszania neutrin?”.",
                "trend, czyli liczba prac w latach albo ranking dziedzin.",
                "author, czyli profil autora albo autorzy konkretnej pracy.",
                "coauthor, czyli współautorzy wskazanej osoby.",
                "direction_authors, czyli kto publikuje w danej dziedzinie.",
                "chitchat i off_topic, czyli zwykła rozmowa albo pytanie spoza zbioru.",
            ]
        )
    )
    story.append(
        P(
            "Przy pierwszym, jasnym pytaniu agent rozpoznaje rodzaj prostymi regułami. Przy dopytaniu, na przykład „a kto to napisał?” albo „a w 2020 roku?”, model najpierw przepisuje pytanie na samodzielne zdanie i dopiero wtedy agent wybiera narzędzie. Dzięki temu dopytanie może odwołać się do wcześniejszej pracy albo osoby."
        )
    )

    story.append(P("4.4. Ścieżka pytania o treść", "h2"))
    story.append(
        P(
            "To jest główna ścieżka RAG. Kolejność jest stała."
        )
    )
    story.append(
        bullets(
            [
                "Użytkownik pisze pytanie w Streamlit.",
                "Streamlit wysyła pytanie przez FastAPI do agenta.",
                "Agent rozpoznaje, że to pytanie o treść.",
                "Wyszukiwanie zamienia pytanie na wektor BGE-M3.",
                "Chroma zwraca 24 publikacje o najbliższym wektorze.",
                "SQLite przez BM25 zwraca 24 publikacje najlepiej pasujące słowami z tytułu, słów kluczowych i abstraktu.",
                "RRF łączy obie listy w jedną.",
                "Z SQLite dociągane są pełniejsze abstrakty.",
                "Klasyfikator przewiduje dziedzinę pytania. Prace z tej dziedziny idą na początek listy, prace bez dziedziny zostają w środku, a prace z innej dziedziny na końcu.",
                "Jeśli agent prosi o więcej niż 5 wyników, wyszukiwanie może jeszcze przepuścić początek listy przez reranker. W zwykłej rozmowie agent prosi o 5 publikacji, więc ten krok jest pomijany. Wyjaśnienie jest niżej.",
                "Agent bierze co najmniej 5 publikacji i dla każdej osobno woła model językowy. Model pisze, o czym jest praca i jak wiąże się z pytaniem.",
                "Agent skleja te opisy w jedną odpowiedź. Streamlit pokazuje tekst i źródła: tytuł, rok i DOI, jeśli DOI jest w rekordzie.",
            ]
        )
    )

    story.append(P("4.5. Ścieżka pytania o trend, autora albo współautorów", "h2"))
    story.append(
        P(
            "Tu model nie przegląda 621 515 rekordów i nie liczy sam. Agent woła zestawienie."
        )
    )
    story.append(
        bullets(
            [
                "Przy pytaniu „jakie kierunki dominują w 2020 roku?” zestawienie liczy w SQLite, ile prac ma każda dziedzina w tym roku, i układa ranking.",
                "Przy pytaniu „jak zmienia się liczba prac z nauk medycznych?” zestawienie liczy prace tej dziedziny w kolejnych latach. Lata spoza zakresu 1900-2026 są pomijane. Odpowiedź mówi, czy widać wzrost, spadek, czy podobny poziom. Streamlit może pokazać wykres.",
                "Przy profilu autora zestawienie znajduje osobę w SQLite, najlepiej po ORCID, i zbiera jej publikacje, lata, dziedziny i współautorów.",
                "Przy współautorach zestawienie liczy osoby, które mają wspólne publikacje ze wskazanym autorem.",
                "Model dostaje już policzony wynik i układa z niego odpowiedź. Jeśli liczby nie ma w wyniku, nie wolno jej dopisać.",
            ]
        )
    )

    story.append(P("4.6. Gdzie jest reranker i czy należy do agenta", "h2"))
    story.append(
        P(
            "Reranker nie jest osobnym pudełkiem na slajdzie i nie jest modelem językowym, który pisze odpowiedź. Należy do modułu wyszukiwania. Agent woła wyszukiwanie, a wyszukiwanie w środku może jeszcze raz ustawić kolejność znalezionych prac."
        )
    )
    story.append(
        P(
            "Kolejność w wyszukiwaniu jest taka: najpierw wektory z Chroma, potem BM25 z SQLite, potem połączenie RRF, potem ustawienie prac z przewidzianej dziedziny, a dopiero na końcu ewentualny reranker. Reranker nie szuka w całym zbiorze. Dostaje pytanie i już znalezione prace, czyta początek tekstu każdej z nich razem z pytaniem i może zmienić kolejność. Model rerankera to BAAI/bge-reranker-v2-m3."
        )
    )
    story.append(
        P(
            "W zwykłej rozmowie reranker jest pomijany. Agent przy pytaniu o treść prosi o co najmniej 5 publikacji, a wyszukiwanie przy takiej krótkiej liście zostawia kolejność po RRF. Powód jest praktyczny: reranker na procesorze trwa kilka sekund. Dlatego na slajdzie z wynikami pokazujemy BM25, wektory i RRF, a nie wynik po rerankerze."
        )
    )
    story.append(
        P(
            "Reranker nie zmienia Recall@10, jeśli dostaje już pierwsze 10 wyników. Może tylko przestawić prace, które już są na liście. W osobnym pomiarze na tych samych 499 pytaniach MRR po takim przestawieniu wzrósł z 0,657 do 0,680, a Recall się nie zmienił. To jest pomiar dodatkowy. W działającej rozmowie ten krok teraz nie pracuje."
        )
    )
    story.append(
        P(
            "Na pytanie „czy reranker jest w agencie?” odpowiedź brzmi: agent go nie uruchamia osobno i nie pokazuje go użytkownikowi. Agent woła wyszukiwanie, a reranker jest ostatnim, opcjonalnym krokiem tego wyszukiwania. Na slajdzie wystarczy powiedzieć, że wyszukiwanie czyta Chroma i SQLite. Jeśli ktoś dopyta o reranker, trzeba powiedzieć, że jest w wyszukiwaniu i w zwykłej rozmowie jest pomijany."
        )
    )

    story.append(P("4.7. Czego agent nie robi", "h2"))
    story.append(
        bullets(
            [
                "Nie przeszukuje całego zbioru modelem językowym.",
                "Nie liczy trendu z pamięci modelu. Trend pochodzi z SQLite.",
                "Nie scala autorów po samym nazwisku.",
                "Nie dopisuje DOI, jeśli DOI nie ma w rekordzie.",
                "Nie wkleja surowego abstraktu jako odpowiedzi. Przy pytaniu o treść model ma streścić pracę własnymi zdaniami.",
            ]
        )
    )

    story.append(P("4.8. Jak to powiedzieć przy slajdzie", "h2"))
    story.append(
        P(
            "Na slajdzie od agenta w dół idą dwie strzałki. Krótsza dochodzi do pasa narzędzi. Dłuższa schodzi do SQLite, bo po wyszukaniu agent dociąga z bazy abstrakt i metadane. Przy mówieniu trzeba powiedzieć wprost, że agent woła albo wyszukiwanie, albo zestawienia. Rerankera na slajdzie nie ma, więc nie trzeba go wymieniać, dopóki ktoś o niego nie zapyta."
        )
    )

    story.append(P("5. Nazwy z wyszukiwania, które trzeba umieć wyjaśnić", "h1"))
    story.append(
        P(
            "Na slajdzie z wynikami i w pytaniach po referacie padają skróty. Poniżej jest każde z nich zwykłym językiem. Na sali nie trzeba czytać całego wzoru. Wystarczy powiedzieć, co dana nazwa robi w naszym systemie."
        )
    )

    story.append(P("5.1. BM25", "h2"))
    story.append(
        P(
            "BM25, czyli Best Matching 25, to sposób ustawiania publikacji przy wyszukiwaniu po słowach. Nie patrzy na znaczenie zdania. Patrzy na to, czy słowa z pytania występują w rekordzie i jak mocno ten rekord do nich pasuje."
        )
    )
    story.append(P("BM25 bierze pod uwagę cztery rzeczy:", "body"))
    story.append(
        bullets(
            [
                "Czy słowo z pytania w ogóle jest w tytule, słowach kluczowych albo abstrakcie.",
                "Jak rzadkie jest to słowo w całym zbiorze. Rzadkie słowo, na przykład nazwisko metody albo kod PACS, waży więcej niż słowo, które jest prawie wszędzie.",
                "Ile razy słowo pojawia się w danej pracy. Kolejne powtórzenia pomagają, ale coraz słabiej. Praca nie wygrywa tylko dlatego, że jedno słowo pada w niej bardzo wiele razy.",
                "Jak długi jest tekst pracy. Długi abstrakt nie powinien wygrywać wyłącznie dlatego, że ma więcej słów.",
            ]
        )
    )
    story.append(
        P(
            "W naszym systemie BM25 działa w SQLite. Najpierw z pytania bierzemy do 8 słów. Pomijamy słowa krótsze niż 3 znaki i słowa pospolite, na przykład „jak”, „the”, „praca”. Pozostałe słowa łączymy przez „albo”, więc praca może wejść na listę, jeśli ma choć część z nich. Potem BM25 ustawia te prace od najlepszego dopasowania. Indeks obejmuje tytuł, słowa kluczowe i abstrakt. Abstrakt jest w indeksie przy 620 914 publikacjach."
        )
    )
    story.append(
        P(
            "BM25 dobrze działa, gdy pytanie powtarza język rekordu. Słabo działa, gdy pytanie jest po polsku, a tytuł po angielsku, bo wtedy wspólnych słów często nie ma. Dlatego w wynikach BM25 ma wysoki Recall przy zdaniu z abstraktu i niski przy polskim tytule."
        )
    )

    story.append(P("5.2. FTS5", "h2"))
    story.append(
        P(
            "FTS5 to Full-Text Search, czyli indeks pełnotekstowy w SQLite. To nie jest osobna metryka. To sposób zapisania tekstów tak, żeby dało się szybko znaleźć prace zawierające dane słowa. BM25 korzysta właśnie z tego indeksu. Bez FTS5 trzeba by przeglądać 621 515 abstraktów przy każdym pytaniu."
        )
    )

    story.append(P("5.3. Wektor, embedding i BGE-M3", "h2"))
    story.append(
        P(
            "Wektor, nazywany też embeddingiem, to lista liczb, która opisuje treść tekstu. U nas jedna publikacja ma jeden wektor złożony z 1024 liczb. Pytanie też zamieniamy na taki wektor. Jeśli dwa teksty są o podobnej rzeczy, ich wektory są blisko siebie, nawet gdy nie mają tych samych słów."
        )
    )
    story.append(
        P(
            "BGE-M3 to model, który robi te wektory. Pełna nazwa to BAAI/bge-m3. Jest wielojęzyczny, więc polskie pytanie może trafić w angielski abstrakt. Tekst do wektora publikacji to tytuł, abstrakt i słowa kluczowe. Jeśli abstraktu nie ma, zostają tytuł i słowa kluczowe."
        )
    )

    story.append(P("5.4. Chroma i podobieństwo kosinusowe", "h2"))
    story.append(
        P(
            "Chroma to baza, w której trzymamy wektory publikacji. Przy pytaniu Chroma porównuje wektor pytania z wektorami prac i zwraca najbliższe. Porównanie idzie miarą kosinusową. W praktyce oznacza to: im bardziej dwa wektory wskazują w tę samą stronę, tym bardziej teksty są do siebie podobne. W tabeli wyników wiersz „wektory” oznacza właśnie to wyszukiwanie w Chroma, bez BM25."
        )
    )

    story.append(P("5.5. RRF", "h2"))
    story.append(
        P(
            "RRF, czyli Reciprocal Rank Fusion, to sposób połączenia dwóch list: listy BM25 i listy wektorów. RRF nie porównuje surowych punktów BM25 z podobieństwem wektorów, bo te liczby są z innych skal. Patrzy tylko na miejsce pracy na każdej liście."
        )
    )
    story.append(
        P(
            "Wzór jest prosty. Za miejsce na jednej liście praca dostaje 1 / (60 + miejsce). Pierwsze miejsce daje 1/61, drugie 1/62, dziesiąte 1/70. Im wyżej praca stoi, tym więcej punktów dostaje. Jeśli praca jest wysoko na obu listach, punkty się dodają. Jeśli jest tylko na jednej liście, też może wejść do wyniku, ale zwykle niżej. Stała 60 sprawia, że różnica między miejscem 1 i 2 nie kasuje całej reszty listy."
        )
    )
    story.append(
        P(
            "Przykład. Praca jest na 2. miejscu w BM25 i na 3. miejscu w wektorach. Inna praca jest na 1. miejscu tylko w wektorach. Po zsumowaniu punktów RRF może wyżej ustawić tę pracę, która jest dobra na obu listach. Dlatego połączenie ma wyższy Recall@10 niż każda droga osobno."
        )
    )

    story.append(P("5.6. Wyszukiwanie hybrydowe", "h2"))
    story.append(
        P(
            "Wyszukiwanie hybrydowe oznacza, że jedno pytanie idzie dwiema drogami naraz: BM25 i wektory. Potem RRF robi z nich jedną listę. W naszym systemie to jest właściwe wyszukiwanie używane przy odpowiedzi. W tabeli wyników ten wiersz nazywa się „połączenie RRF”."
        )
    )

    story.append(P("5.7. Kandydaci i top-k", "h2"))
    story.append(
        P(
            "Kandydaci to prace wzięte z każdej drogi przed połączeniem. U nas z BM25 i z Chroma bierzemy po 24 kandydatów. Top-k to liczba wyników na końcu listy. Recall@10 patrzy na 10 pierwszych miejsc, więc k wynosi 10. Przy zwykłej odpowiedzi o treść agent bierze co najmniej 5 publikacji."
        )
    )

    story.append(P("5.8. Reranker", "h2"))
    story.append(
        P(
            "Reranker to drugi model, u nas BAAI/bge-reranker-v2-m3. Nie szuka prac w całym zbiorze. Dostaje pytanie i już znalezione prace, czyta je razem i może zmienić kolejność. Na slajdzie z wynikami rerankera nie pokazujemy. W zwykłej rozmowie też jest pomijany, bo przy krótkiej liście wystarcza RRF, a reranker na procesorze trwa kilka sekund."
        )
    )

    story.append(P("5.9. RAG", "h2"))
    story.append(
        P(
            "RAG to retrieval-augmented generation. Retrieval to wyszukanie. Generation to ułożenie odpowiedzi. Najpierw BM25, wektory i RRF znajdują publikacje. Potem model językowy opisuje tylko te publikacje. Metryki na slajdzie z wynikami sprawdzają pierwszy krok, czyli czy właściwa praca w ogóle została znaleziona i jak wysoko stała."
        )
    )

    story.append(P("6. Metryki i aktualne wyniki", "h1"))
    story.append(
        P(
            "Metryka wyszukiwania mówi, czy właściwa praca znalazła się na liście i jak wysoko. W naszym pomiarze każde pytanie ma jedną właściwą publikację: tę, z której pytanie powstało."
        )
    )

    story.append(P("6.1. Recall@10", "h2"))
    story.append(
        P(
            "Recall@10 to odsetek pytań, przy których właściwa praca jest wśród 10 pierwszych wyników. Jeśli na 499 pytań właściwa praca weszła do pierwszej dziesiątki w 445 przypadkach, Recall@10 wynosi 0,892. Przy jednej właściwej pracy ta metryka jest najważniejsza. Gdy pracy nie ma w wynikach, model jej nie zobaczy. Późniejsza zmiana kolejności tego nie naprawi."
        )
    )

    story.append(P("6.2. MRR", "h2"))
    story.append(
        P(
            "MRR, czyli mean reciprocal rank, patrzy na miejsce pierwszej właściwej pracy. Miejsce 1 daje 1. Miejsce 2 daje 1/2. Miejsce 5 daje 1/5. Brak pracy w pierwszej dziesiątce daje 0. Potem liczymy średnią po wszystkich pytaniach. MRR rośnie, gdy właściwa praca stoi bliżej początku listy. W naszym pomiarze liczymy MRR na pierwszych 10 miejscach."
        )
    )

    story.append(P("6.3. nDCG@10", "h2"))
    story.append(
        P(
            "nDCG@10 też nagradza wysoką pozycję, ale łagodniej niż MRR, bo używa logarytmu. Miejsce 1 daje 1. Miejsce 2 daje około 0,63. Miejsce 10 daje około 0,29. Przy jednej właściwej pracy nDCG i MRR mówią podobną rzecz: czy praca jest wysoko. Recall mówi rzecz ważniejszą: czy praca w ogóle weszła na listę."
        )
    )

    story.append(P("6.4. Jak mierzyliśmy", "h2"))
    story.append(
        P(
            "Pierwotna próbka nie została zapisana, więc pomiar powtórzyliśmy na nowej próbce. Ziarno losowania to 20261221. Wylosowaliśmy 200 publikacji. Z każdej zrobiliśmy pytanie ze słów kluczowych oraz pytanie będące zdaniem z abstraktu. Do tego 99 angielskich tytułów przetłumaczyliśmy na polski. Razem jest 499 pytań. Sukces oznacza, że wyszukiwarka zwróciła tę samą publikację, z której pytanie powstało."
        )
    )
    story.append(
        P(
            "To jest sprawdzian kontrolowany. Pytanie ze zdania abstraktu jest łatwiejsze niż pytanie studenta, który opisuje temat własnymi słowami. Od kiedy abstrakt jest w indeksie słów, takie zdanie prawie zawsze wraca do swojej pracy. Dlatego tych liczb nie nazywamy wynikiem na dowolnych pytaniach użytkowników. Nazywamy je pomiarem wyszukiwania na 499 pytaniach zbudowanych z rekordów."
        )
    )

    story.append(P("6.5. Aktualne wyniki", "h2"))
    story.append(
        P(
            "Poniżej są aktualne wyniki trzech sposobów wyszukiwania. BM25 to wyszukiwanie po słowach w tytule, słowach kluczowych i abstrakcie. Wektory to samo wyszukiwanie w Chroma. RRF to połączenie listy BM25 i listy wektorów."
        )
    )
    story.append(
        table(
            ["Sposób", "Recall@10", "MRR@10", "nDCG@10", "Trafienia w top 10"],
            [
                ["BM25", "0,774", "0,636", "0,669", "386 z 499"],
                ["wektory", "0,685", "0,549", "0,582", "342 z 499"],
                ["połączenie RRF", "0,892", "0,657", "0,715", "445 z 499"],
            ],
            [3.6 * cm, 2.6 * cm, 2.4 * cm, 2.6 * cm, 4.8 * cm],
        )
    )
    story.append(Spacer(1, 8))
    story.append(P("Recall@10 według rodzaju pytania:", "body"))
    story.append(
        table(
            ["Rodzaj pytania", "Liczba", "BM25", "Wektory", "RRF"],
            [
                ["słowa kluczowe", "200", "0,825", "0,595", "0,825"],
                ["zdanie z abstraktu", "200", "1,000", "0,695", "0,995"],
                ["polski tytuł", "99", "0,212", "0,848", "0,818"],
            ],
            [4.4 * cm, 2.2 * cm, 3.1 * cm, 3.1 * cm, 3.2 * cm],
        )
    )
    story.append(Spacer(1, 8))

    story.append(P("6.6. Co te wyniki oznaczają", "h2"))
    story.append(
        P(
            "Najważniejszy wynik to Recall@10 połączenia RRF: 0,892. To znaczy, że w 445 z 499 pytań właściwa praca była wśród 10 pierwszych wyników. W 54 pytaniach jej tam nie było. Dla odpowiedzi RAG to jest główna liczba, bo model opisuje tylko prace, które wyszukiwanie mu poda."
        )
    )
    story.append(
        P(
            "Sam BM25 ma Recall@10 równy 0,774, czyli 386 z 499. Same wektory mają 0,685, czyli 342 z 499. Połączenie jest wyższe od obu dróg osobno. To jest powód, dla którego w systemie zostawiamy wyszukiwanie hybrydowe, czyli BM25 razem z wektorami, a potem RRF."
        )
    )
    story.append(
        P(
            "MRR połączenia wynosi 0,657. To znaczy, że właściwa praca często jest wysoko, ale nie zawsze na pierwszym miejscu. nDCG@10 połączenia wynosi 0,715 i mówi to samo w łagodniejszej skali. MRR i nDCG są niższe od Recall, bo praca może być w pierwszej dziesiątce i jednocześnie stać na miejscu 6 albo 8. Recall wtedy nadal jest zaliczony, a MRR daje tylko 1/6 albo 1/8."
        )
    )
    story.append(
        P(
            "Podział według rodzaju pytania pokazuje, po co są dwie drogi. Przy polskim tytule BM25 ma Recall 0,212, a wektory 0,848. Tu wygrywają wektory, bo polskie pytanie nie musi mieć tych samych słów co angielski tytuł. Przy zdaniu z abstraktu BM25 ma Recall 1,000, bo to zdanie jest już w indeksie słów. RRF zbiera obie sytuacje: przy polskim tytule ma 0,818, a przy zdaniu z abstraktu 0,995."
        )
    )
    story.append(
        P(
            "Jest też ograniczenie, które trzeba umieć powiedzieć. Przy słowach kluczowych RRF ma ten sam Recall co sam BM25, 0,825, ale niższy MRR: 0,542 wobec 0,585. Połączenie poprawia znalezienie pracy w pierwszej dziesiątce na całym zestawie, ale nie zawsze ustawia ją wyżej niż lepsza z dwóch dróg. Dlatego Recall jest metryką główną, a MRR jest metryką pomocniczą."
        )
    )
    story.append(
        P(
            "Na slajdzie z wynikami wystarczą trzy wiersze: BM25, wektory i RRF, oraz trzy kolumny: Recall@10, MRR@10 i nDCG@10. Jeśli slajd ma być krótszy, wystarczy Recall@10, bo to ta liczba mówi, czy właściwa praca w ogóle trafia do odpowiedzi."
        )
    )

    story.append(P("7. Co mówić na slajdach", "h1"))

    story.append(P("Slajd 1. Tytuł", "h2"))
    story.append(P("Na slajdzie jest tytuł pracy, nazwiska i podpis referatu seminaryjnego."))
    story.append(P("<b>Mówimy.</b> Dzień dobry. Nazywamy się Mateusz Jamroż i Szymon Kiełtyka. Temat naszej pracy to agent do odpowiadania na pytania dotyczące trendów i zależności w publikacjach naukowych. Chodzi o system, któremu można zadać pytanie zwykłym zdaniem, po polsku albo po angielsku, i dostać odpowiedź opartą na zbiorze publikacji, razem ze źródłami."))
    story.append(P("Jeśli zapytają, czy to gotowy produkt: to jest prototyp projektu dyplomowego. Rozmowa, wyszukiwanie i podstawowe zestawienia działają. Część sprawdzeń jakości jest jeszcze przed nami."))

    story.append(P("Slajd 2. Ramowy zakres pracy", "h2"))
    story.append(P("Na slajdzie jest sześć kroków: wczytanie i indeks, klasyfikacja, RAG, analityka, synteza i interfejs, walidacja RAG."))
    story.append(P("<b>Mówimy.</b> Zakres pracy idzie od wczytania zbioru do odpowiedzi i sprawdzenia jakości. Najpierw wczytujemy plik z publikacjami, zapisujemy metadane i budujemy indeks do wyszukiwania. Potem przypisujemy prace do dziedzin. Kolejny krok to RAG: wyszukujemy prace bliskie treści pytania i przekazujemy je modelowi. Osobno liczymy analitykę: trendy w latach, ranking dziedzin, profil autora i współautorów. Na końcu model układa odpowiedź, a okno rozmowy pokazuje tekst, źródła i wykres. Jakość wyszukiwania sprawdzamy przez Recall, MRR i nDCG, a odpowiedź przez zgodność ze źródłami i czas."))
    story.append(P("Na slajdzie RAG jest opisany krótko jako wyszukiwanie semantyczne. W systemie wyszukiwanie jest podwójne: BM25 po słowach i wektory po znaczeniu, a potem połączenie list metodą RRF. Warto to dopowiedzieć jednym zdaniem."))

    story.append(P("Slajd 3. Cel projektu", "h2"))
    story.append(P("Na slajdzie jest problem, cel i cztery przykładowe pytania."))
    story.append(P("<b>Mówimy.</b> Problem jest taki, że zwykła wyszukiwarka zwraca listę prac. Żeby zobaczyć trend, dorobek autora albo powiązanie tematów, trzeba przeglądać rekordy i liczyć je ręcznie. Celem jest agent, który odpowiada po polsku i po angielsku na pytania o cały zbiór i wskazuje źródła odpowiedzi. Przy pytaniu o mieszanie neutrin użytkownik dostaje prace najbliższe treści: tytuł, rok i DOI. Przy pytaniu o kierunki w 2020 roku dostaje ranking z liczbą prac. Przy pytaniu o nauki medyczne dostaje liczbę prac w latach. Przy profilu autora dostaje publikacje, lata, kierunki i współautorów."))

    story.append(P("Slajd 4. Uzasadnienie wyboru tematu", "h2"))
    story.append(P("Na slajdzie jest zdanie, że w polskim systemie RAD-on tego nie ma, i dlatego wybraliśmy ten temat."))
    story.append(P("<b>Mówimy.</b> Temat wybraliśmy dlatego, że w polskim systemie RAD-on tego nie ma. RAD-on udostępnia wykaz publikacji i gotowe raporty. Można przejrzeć rekordy i pobrać zestawienie. Nie da się jednak zadać pytania zwykłym zdaniem i dostać odpowiedzi, która wskazuje prace będące jej podstawą. Przy publikacjach jest lista i wyszukiwanie. Nie ma rozmowy, która znajduje prace po treści pytania i streszcza je ze źródłami. Przy trendach i autorach są dane oraz raporty zbiorcze. Nie da się zapytać o zmianę w latach, o kierunek albo o współautorów i dostać gotowej odpowiedzi. Dlatego budujemy takiego agenta na danych z tego zbioru."))

    story.append(P("Slajd 5. Zbiór danych", "h2"))
    story.append(P("Na slajdzie są liczby zbioru i przykładowy rekord o neutrinach."))
    story.append(P("<b>Mówimy.</b> Pracujemy na zbiorze 621 515 publikacji z RAD-on. Jest w nim 3,28 miliona powiązań publikacji z autorem. 42,1 procent prac ma jednego autora. Najwięcej prac jest z roku 2017: 59 460. Abstrakty są głównie po polsku i po angielsku, a najwięcej jest angielskich. Przykładowy rekord to praca Fixed Points in the Evolution of Neutrino Mixings z 2000 roku. DOI w tym rekordzie nie ma. Abstrakt jest jeden, po angielsku. Słowa kluczowe są kodami klasyfikacji PACS. Autorów jest trzech, w tym dwóch z ORCID."))
    story.append(P("Jeśli zapytają, co to DOI: to stały numer publikacji u wydawcy. W zbiorze ma go 57,8 procent prac. Jeśli zapytają, co to ORCID: to stały numer naukowca. Dzięki niemu dwie osoby o tym samym nazwisku zostają osobnymi osobami. Jeśli zapytają o języki: abstrakt angielski ma 547 325 prac, a polski 235 305. Do wyszukiwania zapisujemy jedną wersję, najpierw angielską."))

    story.append(P("Slajd 6. Jakość danych i przyjęte rozwiązania", "h2"))
    story.append(P("Na slajdzie są cztery problemy: brak DOI, brak abstraktu, zły rok i to samo nazwisko przy różnych ORCID."))
    story.append(P("<b>Mówimy.</b> Zbiór jest duży, ale nie każdy rekord jest pełny. DOI brakuje w 262 507 rekordach, czyli w 42,2 procent. DOI pokazujemy tylko tam, gdzie jest w rekordzie. Abstraktu brakuje w 601 rekordach. Wtedy wektor powstaje z tytułu i słów kluczowych. Rok spoza zakresu 1900-2026 ma 161 rekordów, na przykład minus 1 albo 2916. Taka praca zostaje w bazie, ale nie wchodzi do trendów. Osobny problem to to samo imię i nazwisko przy różnych numerach ORCID. Na slajdzie jest 3 411 takich nazw. Dlatego autora rozpoznajemy najpierw po ORCID, potem po uuid, a na końcu po identyfikatorze z rekordu. Samo nazwisko nie wystarcza, bo scaliłoby różne osoby."))

    story.append(P("Slajd 7. Istniejące rozwiązania", "h2"))
    story.append(P("Na slajdzie jest porównanie modelu bez bazy, systemów do treści prac, narzędzi do przeglądu, baz bibliometrycznych, portali z danymi i naszego agenta. Przy każdym wierszu trzeba podać przykład."))
    story.append(P("<b>Mówimy.</b> Każde z istniejących narzędzi rozwiązuje część problemu. Model bez bazy, na przykład ChatGPT bez podłączonego zbioru, szybko odpowiada zwykłym zdaniem, ale może zmyślić źródła. Walters i Wilder pokazali to na cytowaniach generowanych przez ChatGPT. Systemy do treści prac, na przykład PaperQA2, OpenScholar, SQuAI i SciRAG, wyszukują publikacje, streszczają je i podają cytowania. Odpowiadają jednak o treści prac, a nie prowadzą rozmowy o całym naszym zbiorze, o trendach i o autorach. Narzędzia do przeglądu, na przykład Elicit i Consensus, zestawiają prace i pomagają w przeglądzie literatury. Nie prowadzą rozmowy o lokalnym korpusie. Bazy bibliometryczne, na przykład Scopus i Dimensions, pokazują liczbę publikacji w latach, autorów i dziedziny. To jest analiza po wyszukiwaniu, bez rozmowy. Portale z danymi, u nas przede wszystkim RAD-on, dają rekordy i gotowe raporty, ale nie odpowiadają na dowolne pytanie użytkownika. Nasz agent łączy rozmowę, treść prac, trendy i autorów na jednym lokalnym zbiorze. Część modułów jest jeszcze w budowie."))
    story.append(P("Jeśli zapytają o AnalyticsGPT: to system do pytań naukometrycznych, na przykład o liczby i wskaźniki, a nie wyszukiwarka treści abstraktów. Jeśli zapytają, czym różnimy się od OpenScholar albo PaperQA2: tamte systemy odpowiadają o literaturze naukowej, a my dokładamy rozmowę o trendach, dziedzinach, profilu autora i współautorach na zbiorze RAD-on."))

    story.append(P("Slajd 8. Architektura systemu", "h2"))
    story.append(P("Na slajdzie są cztery pasy i strzałki między interfejsem, agentem, modelem, wyszukiwaniem, zestawieniami, Chroma, SQLite, wektorami, plikiem JSONL i klasyfikacją. Dokładny opis działania jest w rozdziale 4."))
    story.append(P("<b>Mówimy.</b> Architektura ma dwie części: to, co dzieje się raz przed rozmową, i to, co dzieje się przy każdym pytaniu. Przygotowanie zaczyna się od pliku JSONL z 621 515 publikacjami. Z tego pliku zapisujemy do SQLite publikacje, autorów, kierunki i indeks słów. Z tytułu, abstraktu i słów kluczowych liczymy wektor modelem BGE-M3. Każda publikacja dostaje jeden wektor o 1024 wymiarach i ten wektor trafia do bazy Chroma. Ten sam wektor idzie do klasyfikacji, a przypisana dziedzina wraca do SQLite. Przy rozmowie użytkownik pisze w Streamlit. Pytanie idzie przez FastAPI do agenta. Agent rozpoznaje rodzaj pytania. Jeśli pytanie dotyczy treści, uruchamia wyszukiwanie. Wyszukiwanie czyta Chroma i SQLite: porównuje wektory i szuka słów przez BM25, a potem łączy obie listy. Jeśli pytanie dotyczy trendu, rankingu, autora albo współautorów, agent uruchamia zestawienia, a zestawienia czytają SQLite. Model językowy dostaje znalezione prace albo policzone liczby i układa odpowiedź. Agent składa tę odpowiedź ze źródłami i oddaje ją do okna rozmowy."))
    story.append(P("Jeśli zapytają, co jest w Chroma: wektory publikacji. Jeśli zapytają, co jest w SQLite: rekordy, autorzy, dziedziny i indeks słów. Model językowy w prototypie to Qwen3.8 27B. Nie jest źródłem faktów o zbiorze. Jeśli zapytają o reranker: należy do wyszukiwania, a nie do osobnego pudełka na slajdzie. Agent woła wyszukiwanie. W zwykłej rozmowie reranker jest pomijany, bo agent bierze 5 publikacji i wtedy wystarcza kolejność po RRF."))

    story.append(P("Slajd 9. Wyniki wyszukiwania", "h2"))
    story.append(
        P(
            "To jest slajd, który dokładamy. Na slajdzie powinny być aktualne wyniki trzech sposobów: BM25, wektory i połączenie RRF. Proponowana tabela:"
        )
    )
    story.append(
        table(
            ["Sposób", "Recall@10", "MRR@10", "nDCG@10"],
            [
                ["BM25", "0,774", "0,636", "0,669"],
                ["wektory", "0,685", "0,549", "0,582"],
                ["połączenie RRF", "0,892", "0,657", "0,715"],
            ],
            [5.5 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm],
        )
    )
    story.append(Spacer(1, 8))
    story.append(P("<b>Mówimy.</b> Tu są aktualne wyniki wyszukiwania na 499 pytaniach zbudowanych z rekordów. Każde pytanie ma jedną właściwą pracę. BM25 to wyszukiwanie po słowach: sprawdza, czy słowa z pytania są w tytule, słowach kluczowych albo abstrakcie, i ustawia prace od najlepszego dopasowania. Wektory porównują znaczenie pytania z treścią publikacji, nawet gdy nie ma wspólnych słów. RRF łączy obie listy i patrzy na miejsce pracy, a nie na surowe punkty. Recall@10 mówi, w ilu pytaniach właściwa praca była wśród 10 pierwszych wyników. MRR i nDCG mówią, jak wysoko stała. Najważniejszy jest Recall@10, bo jeśli właściwej pracy nie ma na liście, model jej nie opisze. Sam BM25 ma Recall@10 równy 0,774. Same wektory mają 0,685. Połączenie RRF ma 0,892. To znaczy, że właściwa praca weszła do pierwszej dziesiątki w 445 z 499 pytań. MRR tego połączenia wynosi 0,657, a nDCG@10 wynosi 0,715. Połączenie jest lepsze od każdej drogi osobno, dlatego w systemie zostawiamy wyszukiwanie hybrydowe. Te pytania powstały ze słów kluczowych, ze zdań abstraktu i z polskich tłumaczeń tytułów, więc to sprawdzian kontrolowany, a nie pomiar na dowolnych pytaniach studentów."))
    story.append(P("Jeśli zapytają, co to BM25: to ranking prac po słowach. Rzadkie słowo waży więcej niż słowo pospolite, a długi abstrakt nie wygrywa tylko dlatego, że jest długi. Jeśli zapytają, dlaczego wektory są potrzebne, skoro BM25 ma wyższy Recall: przy polskim tytule BM25 ma tylko 0,212, a wektory 0,848. Jeśli zapytają, dlaczego BM25 jest potrzebny: przy zdaniu z abstraktu BM25 ma 1,000, a wektory 0,695. RRF zbiera obie sytuacje. Jeśli zapytają, co to RRF: łączy dwie listy według miejsc, a nie według surowych punktów."))

    story.append(P("Slajd 10. Osiągnięte i planowane rezultaty", "h2"))
    story.append(P("Na slajdzie po lewej jest to, co już działa, a po prawej sprawdzenia, które jeszcze domykamy."))
    story.append(P("<b>Mówimy.</b> Po lewej jest to, co już działa. Zbiór jest wczytany: tytuł, rok, abstrakt i autorzy. Publikacje są przygotowane do wyszukiwania. Pytanie o treść zwraca prace i źródła odpowiedzi. Da się zapytać o lata, profil autora i współautorów. Rozmowa działa w oknie, po polsku i po angielsku. Dopytanie może odwołać się do wcześniejszej pracy albo osoby. Po prawej są sprawdzenia, które jeszcze domykamy: zgodność odpowiedzi ze źródłami, jakość klasyfikacji, zgodność liczb i osób ze zbiorem, zmiana tematyki wewnątrz dziedziny oraz czas odpowiedzi."))
    story.append(P("Na tym slajdzie Recall i MRR nadal stoją w kolumnie planowanych. Skoro dokładamy osobny slajd z wynikami, tutaj nie trzeba powtarzać całej tabeli. Jeśli ktoś zapyta, odsyłamy do slajdu z wynikami i mówimy, że główny wynik to Recall@10 połączenia RRF równy 0,892."))

    story.append(P("Slajd 11. Problemy i przyszły rozwój", "h2"))
    story.append(P("Na slajdzie jest sześć ryzyk i sześć punktów dalszego rozwoju."))
    story.append(P("<b>Mówimy.</b> Widzimy sześć ryzyk. Model może odejść od kontekstu albo oprzeć się na słabej pracy. Zła dziedzina psuje ranking i trend. Niejasna nazwa dziedziny utrudnia pytanie o temat. Niepełny rekord daje uboższą odpowiedź. Pytanie i publikacja mogą być w różnych językach. Zbyt długa odpowiedź utrudnia rozmowę. Dalej chcemy lepiej łączyć prace tej samej osoby, podnieść Recall, dopracować podział publikacji i nazwy dziedzin, dobrać model pod zgodność ze źródłami i czas rozmowy oraz pokazywać zmianę tematyki wewnątrz dziedziny. Poza zakresem zostają konta użytkowników, wdrożenie produkcyjne i pełne teksty publikacji."))

    story.append(P("Slajd 12. Źródła", "h2"))
    story.append(P("Na slajdzie jest lista prac i narzędzi. Po tym slajdzie są jeszcze zrzuty."))
    story.append(P("<b>Mówimy.</b> Na tym slajdzie są źródła. Z przeglądu korzystamy z prac o odpowiedziach modeli i o cytowaniach, z prac o systemach do literatury naukowej, z opisu modelu BGE-M3, z pracy o łączeniu rankingów wyszukiwania oraz z prac bibliometrycznych. Z narzędzi i danych korzystamy między innymi z PaperQA2, OpenScholar, Elicit, Consensus, Scopus, Dimensions i RAD-on. Za chwilę pokażemy jeszcze zrzuty działającego systemu, a potem chętnie odpowiemy na pytania."))

    story.append(P("Slajd 13. Zrzuty działającego systemu", "h2"))
    story.append(P("Na slajdzie są cztery zrzuty: odpowiedź o uczeniu maszynowym, trend z lat 2010-2020, profil Stefana Pokorskiego i jego współautorzy."))
    story.append(P("<b>Mówimy.</b> Na koniec cztery zrzuty z działającego okna. Pierwsze pytanie brzmi: jakie publikacje dotyczą uczenia maszynowego i sieci neuronowych. System zwraca pięć publikacji i przy każdej pisze, o czym jest praca oraz jak wiąże się z pytaniem. To jest opis modelu, a nie wklejony abstrakt. Drugie pytanie dotyczy tematyki nauk ścisłych i przyrodniczych w latach 2010-2020. Widać liczbę prac w kolejnych latach i wykres. Trzeci zrzut to profil Stefana Pokorskiego: ORCID, liczba prac, dziedziny i przykładowa publikacja, ta sama praca o neutrinach. Czwarty zrzut to współautorzy: przy Stefanie Pokorskim system pokazuje między innymi Wojciecha Królikowskiego i Piotra Chankowskiego. Dziękujemy. Chętnie odpowiemy na pytania."))
    story.append(P("Ten slajd nie ma tytułu. Trzeba od razu powiedzieć, że to zrzuty z okna rozmowy."))

    story.append(P("8. Pytania, które mogą paść", "h1"))
    story.append(P("<b>Czym to się różni od zwykłego czatu?</b> Zwykły model może podać pracę, której nie ma w zbiorze. U nas model dostaje konkretne rekordy albo liczby z bazy. Odpowiedź ma źródła."))
    story.append(P("<b>Co to jest DOI?</b> Stały numer publikacji. W zbiorze ma go 359 008 prac. Gdy go nie ma, pokazujemy tytuł i rok."))
    story.append(P("<b>Co to jest ORCID?</b> Stały numer naukowca. Używamy go do rozpoznania autora, bo samo nazwisko może wskazywać kilka osób."))
    story.append(P("<b>Co to jest BM25?</b> To sposób ustawiania prac przy wyszukiwaniu po słowach. Liczy się, czy słowa z pytania są w rekordzie, jak rzadkie są w zbiorze, ile razy padają w danej pracy i jak długi jest tekst. U nas BM25 działa w SQLite na tytule, słowach kluczowych i abstrakcie."))
    story.append(P("<b>Co to jest RRF?</b> To połączenie listy BM25 i listy wektorów. Każda lista daje punkty za miejsce: im wyżej praca stoi, tym więcej punktów. Praca wysoko na obu listach wychodzi wyżej."))
    story.append(P("<b>Co to jest wektor albo embedding?</b> Lista 1024 liczb opisująca treść. Robi ją model BGE-M3. Chroma szuka publikacji, których wektor jest najbliższy wektorowi pytania."))
    story.append(P("<b>Czy reranker jest częścią agenta?</b> Agent woła wyszukiwanie. Reranker jest ostatnim, opcjonalnym krokiem wyszukiwania. Nie jest osobnym modelem odpowiedzi i nie ma własnego pudełka na slajdzie. W zwykłej rozmowie jest pomijany, bo agent bierze 5 publikacji."))
    story.append(P("<b>Co robi agent, a co robi model?</b> Agent rozpoznaje pytanie, woła wyszukiwanie albo zestawienie i składa odpowiedź ze źródłami. Model układa zdania z tego, co dostał. Liczby trendu i listy autorów pochodzą z SQLite."))
    story.append(P("<b>Która metryka jest najważniejsza?</b> Recall@10. Mówi, czy właściwa praca w ogóle weszła na listę. MRR i nDCG mówią, jak wysoko stała."))
    story.append(P("<b>Ile wynosi Recall@10?</b> Dla połączenia RRF 0,892, czyli 445 z 499 pytań. Sam BM25: 0,774. Same wektory: 0,685."))
    story.append(P("<b>Co oznacza MRR 0,657?</b> Właściwa praca często jest wysoko, ale nie zawsze na pierwszym miejscu. Ta liczba jest średnią z odwrotności miejsca."))
    story.append(P("<b>Czy model cytuje abstrakt?</b> Nie. Ma streścić pracę własnymi zdaniami. Abstrakt zostaje w danych i przy źródłach."))
    story.append(P("<b>Skąd dziedziny?</b> Przypisujemy je sami, w sześciu grupach. Gdy decyzja jest niepewna, praca zostaje bez etykiety i nadal jest wyszukiwalna."))
    story.append(P("<b>Czego system nie obejmuje?</b> Kont użytkowników, wdrożenia produkcyjnego, pełnych tekstów i afiliacji. Pracujemy na metadanych publikacji."))

    story.append(P("9. Zamknięcie, jeśli zostanie czas", "h1"))
    story.append(P("<b>Mówimy.</b> Podsumowując: mamy lokalny zbiór publikacji, wyszukiwanie BM25 i wyszukiwanie wektorowe, zestawienia o latach i autorach oraz rozmowę, która pokazuje źródła. Aktualny Recall@10 połączenia RRF wynosi 0,892 na 499 pytaniach z rekordów. Dalej sprawdzamy zgodność odpowiedzi ze źródłami i czas rozmowy."))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.2 * cm,
        title="Co mówić na referacie seminaryjnym",
        author="Mateusz Jamroż, Szymon Kiełtyka",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUT)


if __name__ == "__main__":
    build()
