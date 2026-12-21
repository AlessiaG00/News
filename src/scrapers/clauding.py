import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests
from bs4 import BeautifulSoup

from logger import get_logger
from src.config import CLAUDING_RSS_URL, HEADERS, REQUEST_TIMEOUT

logger = get_logger(__name__)


def clean_text(text):
    if not text:
        return ""
    soup = BeautifulSoup(str(text), "html.parser")
    testo = re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()
    # la pulizia lascia uno spazio prima della punteggiatura ('prodotto .')
    return re.sub(r"\s+([.,;:!?])", r"\1", testo)


def _testo(item, tag):
    el = item.find(tag)
    return "".join(el.itertext()).strip() if el is not None else ""


def _data(pub_date):
    """'Tue, 24 Nov 2026 00:00:00 GMT' -> datetime aware, oppure None."""
    if not pub_date:
        return None
    try:
        data = parsedate_to_datetime(pub_date)
    except (TypeError, ValueError):
        return None
    return data if data.tzinfo else data.replace(tzinfo=timezone.utc)


def get_clauding_latest():
    """Restituisce l'ultimo articolo di clauding.de."""

    response = requests.get(CLAUDING_RSS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    root = ET.fromstring(response.content)

    voci = []
    for item in root.findall("./channel/item"):
        titolo = clean_text(_testo(item, "title"))
        link = _testo(item, "link")
        if not titolo or not link:
            continue
        voci.append({
            "titolo": titolo,
            "sommario": clean_text(_testo(item, "description")),
            "data": _data(_testo(item, "pubDate")),
            "pubDate": _testo(item, "pubDate"),
            "link": link,
        })

    if not voci:
        logger.warning("Clauding: nessun articolo leggibile nel feed RSS")
        return None

    # Il più recente per data (a parità vale l'ordine del feed)
    voci.sort(
        key=lambda v: v["data"] or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    ultima = voci[0]

    pubblicato = (
        ultima["data"].strftime("%d/%m/%Y") if ultima["data"] else ultima["pubDate"]
    )
    logger.info(f"Clauding: scelto '{ultima['titolo'][:60]}' ({pubblicato})")

    return {
        "titolo": ultima["titolo"],
        "sommario": ultima["sommario"],
        "pubblicato": pubblicato,
        "link": ultima["link"],
    }


if __name__ == "__main__":
    # Esegui dalla root della repo:  python -m src.scrapers.clauding
    articolo = get_clauding_latest()

    if articolo:
        print("TITOLO:", articolo["titolo"])
        print("SOMMARIO:", articolo["sommario"])
        print("PUBBLICATO:", articolo["pubblicato"])
        print("LINK:", articolo["link"])
    else:
        print("Nessun articolo trovato.")