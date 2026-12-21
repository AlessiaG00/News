import re
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from logger import get_logger
from src.config import (
    CLAUDE_DEV_ARTICLE_PATTERN,
    CLAUDE_DEV_DATE_PATTERN,
    CLAUDE_DEV_TITLE_SUFFIX,
    CLAUDE_DEV_URL,
    HEADERS,
    MESI_EN,
    REQUEST_TIMEOUT,
)

logger = get_logger(__name__)

ARTICLE_PATTERN = re.compile(CLAUDE_DEV_ARTICLE_PATTERN)
DATE_PATTERN = re.compile(CLAUDE_DEV_DATE_PATTERN)


# ------------------------------------------------------------
# UTILITÀ
# ------------------------------------------------------------

def clean_text(text):
    if not text:
        return ""
    soup = BeautifulSoup(str(text), "html.parser")
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()


def _normalizza_url(href):
    url = urljoin(CLAUDE_DEV_URL, href.strip())
    return url.split("?")[0].split("#")[0]


def _data_da_match(match):
    mese, giorno, anno = match.groups()
    try:
        return datetime(int(anno), MESI_EN[mese[:3].lower()], int(giorno))
    except (ValueError, KeyError):
        return None


def _meta(soup, *nomi):
    for nome in nomi:
        tag = soup.find("meta", attrs={"property": nome}) or soup.find(
            "meta", attrs={"name": nome}
        )
        if tag and tag.get("content"):
            return tag["content"].strip()
    return ""


# ------------------------------------------------------------
# LISTA
# ------------------------------------------------------------

def _lista_voci():
    """Articoli della home con data: [{titolo_grezzo, data, link}], senza duplicati."""

    response = requests.get(CLAUDE_DEV_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    voci = []
    viste = set()

    for a in soup.find_all("a", href=True):

        link = _normalizza_url(a["href"])
        if not ARTICLE_PATTERN.match(link) or link in viste:
            continue

        testo = clean_text(a.get_text(" ", strip=True))
        match = DATE_PATTERN.search(testo)
        if not match:
            continue  # link senza data (es. solo immagine)

        # Titolo grezzo (solo per il ripiego): testo senza data e tempo di lettura
        grezzo = testo.replace(match.group(0), " ", 1)
        grezzo = re.sub(r"\b\d+\s*minutes?\b", " ", grezzo, flags=re.I)

        viste.add(link)
        voci.append({
            "titolo_grezzo": re.sub(r"\s+", " ", grezzo).strip(),
            "data": _data_da_match(match),
            "link": link,
        })

    return voci


# ------------------------------------------------------------
# ARTICOLO
# ------------------------------------------------------------

def _leggi_articolo(voce):
    """
    Restituisce (titolo, sommario, data) dalla pagina dell'articolo.
    Se la pagina non si apre ripiega sui dati della lista.
    """

    try:
        response = requests.get(voce["link"], headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.warning(f"claude.dev: impossibile aprire {voce['link']} - {e}")
        return voce["titolo_grezzo"], "", voce["data"]

    soup = BeautifulSoup(response.text, "html.parser")

    titolo = _meta(soup, "og:title", "twitter:title")
    if not titolo:
        h1 = soup.find("h1")
        titolo = clean_text(h1.get_text(" ", strip=True)) if h1 else ""
    if CLAUDE_DEV_TITLE_SUFFIX and titolo.endswith(CLAUDE_DEV_TITLE_SUFFIX):
        titolo = titolo[: -len(CLAUDE_DEV_TITLE_SUFFIX)].strip()

    sommario = _meta(soup, "description", "og:description")

    # Data: article:published_time ("2026-12-16"), altrimenti quella della lista
    data = voce["data"]
    pubblicata = _meta(soup, "article:published_time")
    if pubblicata:
        try:
            data = datetime.fromisoformat(pubblicata.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            pass

    return titolo or voce["titolo_grezzo"], sommario, data


# ------------------------------------------------------------
# FUNZIONE PUBBLICA
# ------------------------------------------------------------

def get_claude_dev_latest():
    """Restituisce l'ultimo articolo del blog claude.dev."""

    voci = _lista_voci()

    if not voci:
        logger.warning(
            "claude.dev: nessun articolo con data trovato nella home "
            "(probabile layout cambiato, blocco anti-bot o rendering lato client)"
        )
        return None

    # Il più recente per data della lista (a parità vale l'ordine della pagina)
    voci.sort(key=lambda v: v["data"] or datetime.min, reverse=True)
    ultima = voci[0]

    titolo, sommario, data = _leggi_articolo(ultima)
    if not titolo:
        logger.warning(f"claude.dev: articolo senza titolo, scartato ({ultima['link']})")
        return None

    pubblicato = data.strftime("%d/%m/%Y") if data else ""
    logger.info(f"claude.dev: scelto '{titolo[:60]}' ({pubblicato or 'senza data'})")

    return {
        "titolo": titolo,
        "sommario": sommario,
        "pubblicato": pubblicato,
        "link": ultima["link"],
    }


if __name__ == "__main__":
    # Esegui dalla root della repo:  python -m src.scrapers.claude_dev
    articolo = get_claude_dev_latest()

    if articolo:
        print("TITOLO:", articolo["titolo"])
        print("SOMMARIO:", articolo["sommario"])
        print("PUBBLICATO:", articolo["pubblicato"])
        print("LINK:", articolo["link"])
    else:
        print("Nessun articolo trovato.")