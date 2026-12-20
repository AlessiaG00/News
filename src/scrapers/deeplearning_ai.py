import re
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from logger import get_logger
from src.config import (
    HEADERS,
    MESI_EN,
    REQUEST_TIMEOUT,
    DEEPLEARNING_AI_ARTICLE_PATTERN,
    DEEPLEARNING_AI_DATA_POINTS_URL,
    DEEPLEARNING_AI_DATE_PATTERN,
    DEEPLEARNING_AI_RESEARCH_URL,
    DEEPLEARNING_AI_URL,
)

logger = get_logger(__name__)

ARTICLE_PATTERN = re.compile(DEEPLEARNING_AI_ARTICLE_PATTERN)
DATE_PATTERN = re.compile(DEEPLEARNING_AI_DATE_PATTERN)
HEADINGS = ["h1", "h2", "h3", "h4"]
MAX_SALITA = 7  # quanti livelli risalire cercando il contenitore della card


def clean_text(text):
    if not text:
        return ""
    soup = BeautifulSoup(str(text), "html.parser")
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()


def _normalizza_url(base, href):
    url = urljoin(base, href.strip())
    return url.split("?")[0].split("#")[0]


def _data_da_match(match):
    """Match di DATE_PATTERN -> datetime, oppure None."""
    mese, giorno, anno = match.groups()
    try:
        return datetime(int(anno), MESI_EN[mese[:3].lower()], int(giorno))
    except (ValueError, KeyError):
        return None


def _card_di(base, ancora, link):
    """
    Risale dal link al contenitore della card: il primo antenato (o il link
    stesso) che contiene un titolo. Se prima contiene anche un altro articolo
    si è saliti troppo: la card non è identificabile e si restituisce None.
    """
    nodo = ancora
    for _ in range(MAX_SALITA):
        if nodo is None or nodo.name in ("body", "html", "[document]"):
            return None

        altri = {
            _normalizza_url(base, a["href"])
            for a in nodo.find_all("a", href=True)
        }
        altri = {u for u in altri if ARTICLE_PATTERN.match(u)} - {link}
        if altri:
            return None

        if nodo.find(HEADINGS):
            return nodo
        nodo = nodo.parent

    return None


def _data_della_card(card):
    """Prima data in un testo breve (un'etichetta, non una frase della
    descrizione); in mancanza, la prima data in tutto il testo della card."""
    for s in card.find_all(string=True):
        testo = clean_text(s)
        if 0 < len(testo) <= 40:
            m = DATE_PATTERN.search(testo)
            if m:
                return m
    return DATE_PATTERN.search(clean_text(card.get_text(" ", strip=True)))


def _sommario_della_card(card, data_match):
    """Testo della card senza titolo, link di tag/categoria, data, tempo di
    lettura e 'Read more': quello che resta è la descrizione."""
    copia = BeautifulSoup(str(card), "html.parser")

    for t in copia.find_all(HEADINGS):
        t.decompose()
    for a in copia.find_all("a", href=True):
        if "/the-batch/tag/" in a["href"]:
            a.decompose()

    testo = clean_text(copia.get_text(" ", strip=True))
    if data_match:
        testo = testo.replace(data_match.group(0), " ", 1)
    testo = re.sub(r"\b\d+\s*min read\b", " ", testo, flags=re.I)
    testo = re.sub(r"\bRead more\b", " ", testo, flags=re.I)
    testo = re.sub(r"[·•]", " ", testo)
    return re.sub(r"\s+", " ", testo).strip()


def _voci_pagina(url):
    """Legge una pagina e restituisce le card trovate, nell'ordine della pagina."""

    response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    voci = []
    viste = set()

    for a in soup.find_all("a", href=True):

        link = _normalizza_url(url, a["href"])
        if not ARTICLE_PATTERN.match(link) or link in viste:
            continue

        card = _card_di(url, a, link)
        if card is None:
            continue

        titolo = clean_text(card.find(HEADINGS).get_text(" ", strip=True))
        if not titolo:
            continue

        data_match = _data_della_card(card)

        viste.add(link)
        voci.append({
            "titolo": titolo,
            "sommario": _sommario_della_card(card, data_match),
            "data": _data_da_match(data_match) if data_match else None,
            "link": link,
        })

    return voci


def _ultimo(nome, url):
    """L'articolo più recente della pagina (a parità di data vale l'ordine
    della pagina). None se non si trova nessuna card."""

    voci = _voci_pagina(url)

    if not voci:
        logger.warning(
            f"{nome}: nessuna card trovata in {url} (probabile layout "
            f"cambiato, blocco anti-bot o rendering lato client)"
        )
        return None

    voci.sort(key=lambda v: v["data"] or datetime.min, reverse=True)
    ultima = voci[0]

    data_txt = ultima["data"].strftime("%d/%m/%Y") if ultima["data"] else ""
    logger.info(f"{nome}: scelto '{ultima['titolo'][:60]}' ({data_txt or 'senza data'})")

    return {
        "titolo": ultima["titolo"],
        "sommario": ultima["sommario"],
        "pubblicato": data_txt,
        "link": ultima["link"],
    }


def get_deeplearning_ai_latest():
    """Ultimo numero settimanale di The Batch."""
    return _ultimo("The Batch", DEEPLEARNING_AI_URL)


def get_deeplearning_ai_data_points_latest():
    """Ultimo articolo del tag Data Points."""
    return _ultimo("Data Points", DEEPLEARNING_AI_DATA_POINTS_URL)


def get_deeplearning_ai_research_latest():
    """Ultimo articolo del tag ML Research."""
    return _ultimo("ML Research", DEEPLEARNING_AI_RESEARCH_URL)


if __name__ == "__main__":
    # Esegui dalla root della repo:  python -m src.scrapers.deeplearning_ai
    for nome, funzione in (
        ("THE BATCH", get_deeplearning_ai_latest),
        ("DATA POINTS", get_deeplearning_ai_data_points_latest),
        ("ML RESEARCH", get_deeplearning_ai_research_latest),
    ):
        print(f"\n--- {nome} ---")
        articolo = funzione()
        if articolo:
            print("TITOLO:", articolo["titolo"])
            print("SOMMARIO:", articolo["sommario"])
            print("PUBBLICATO:", articolo["pubblicato"])
            print("LINK:", articolo["link"])
        else:
            print("Nessun articolo trovato.")