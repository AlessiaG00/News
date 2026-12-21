
import os
from dotenv import load_dotenv

load_dotenv()


# Giornali di input
FEED_URLS = {
    "Repubblica": "https://www.repubblica.it/rss/tecnologia/rss2.0.xml",
    "Sole24Ore": "https://www.ilsole24ore.com/rss/tecnologia.xml",
    "BBC": "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "Guardian": "https://www.theguardian.com/technology/rss",
    "NYT": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml"
}

CORRIERE_SECTION_URL = "https://www.corriere.it/tecnologia/"
CORRIERE_FIRST_LINK_SELECTOR = "article a[href], h2 a[href], h3 a[href]"

IL_POST_SECTION_URL = "https://www.ilpost.it/tag/intelligenza-artificiale/"
IL_POST_FIRST_LINK_SELECTOR = "article a[href], h2 a[href], h3 a[href]"


# --- AI Blog ---

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0 Safari/537.36"
    )
}

REQUEST_TIMEOUT = 20

#### Open AI

OPENAI_URLS = [
    "https://openai.com/it-IT/news/research/",
    "https://openai.com/it-IT/news/product-releases/",
]


OPENAI_CATEGORY_LABELS = ["Ricerca", "Prodotto"]

OPENAI_RSS_URL = "https://openai.com/news/rss.xml"

OPENAI_RSS_CATEGORIES = ["Research", "Product", "Ricerca", "Prodotto"]

OPENAI_CANDIDATES_TO_CHECK = 5

OPENAI_ARTICLE_PATTERN = r"^https://openai\.com/index/[^/]+/?$"

MESI_IT = {
    "gen": 1, "feb": 2, "mar": 3, "apr": 4, "mag": 5, "giu": 6,
    "lug": 7, "ago": 8, "set": 9, "ott": 10, "nov": 11, "dic": 12,
}

### ANTHROPIC
ANTHROPIC_URL = "https://www.anthropic.com/news"

ANTHROPIC_CATEGORY_FILTER = "Announcements"

ANTHROPIC_KNOWN_CATEGORIES = [
    "Announcements",
    "Product",
    "Partnerships",
    "Policy",
    "Safeguards",
    "Security",
    "Features",
    "Science",
    "Economics",
    "Agents",
    "Societal Impacts",
    "Alignment",
    "Research",
    "Commitments",
]

ANTHROPIC_DATE_PATTERN = (
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s+\d{4}"
)

ANTHROPIC_ARTICLE_PATTERN = r"^https://www\.anthropic\.com/[^?#]+$"

MESI_EN = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


# --- Google Research ------------------------------------------

GOOGLE_RESEARCH_RSS_URL = "https://research.google/blog/rss/"
GOOGLE_RESEARCH_CATEGORY_FILTER = None

# --- Google DeepMind ------------------------------------------

DEEPMIND_RSS_URL = "https://deepmind.google/blog/rss.xml"

### DEEPSEEK 

DEEPSEEK_ENTRY_URL = "https://api-docs.deepseek.com/news/news260424"
DEEPSEEK_NEWS_LINK_PATTERN = r"^https://api-docs\.deepseek\.com/news/news\d+/?$"

DEEPSEEK_DATE_SUFFIX_PATTERN = r"\s+(\d{4})/(\d{2})/(\d{2})\s*$"


### --- Deep Learning AI ------

DEEPLEARNING_AI_URL = "https://www.deeplearning.ai/the-batch"
DEEPLEARNING_AI_DATA_POINTS_URL = "https://www.deeplearning.ai/the-batch/tag/data-points"
DEEPLEARNING_AI_RESEARCH_URL = "https://www.deeplearning.ai/the-batch/tag/research"

DEEPLEARNING_AI_ARTICLE_PATTERN = (
    r"^https://www\.deeplearning\.ai/the-batch/"
    r"(?!about/?$|search/?$|past-issues/?$)[^/?#]+/?$"
)

# Data con mese abbreviato o per esteso: "Dec 18, 2026", "December 16, 2026"
DEEPLEARNING_AI_DATE_PATTERN = (
    r"\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|"
    r"Dec(?:ember)?)\.?\s+(\d{1,2}),\s+(\d{4})\b"
)


# --- claude.dev (blog tecnico degli sviluppatori Anthropic) ----

CLAUDE_DEV_URL = "https://claude.dev/"

CLAUDE_DEV_ARTICLE_PATTERN = r"^https://claude\.dev/blog/[^/?#]+/?$"

CLAUDE_DEV_DATE_PATTERN = (
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),\s+(20\d{2})"
)

CLAUDE_DEV_TITLE_SUFFIX = " / claude.dev Blog"
CLAUDING_RSS_URL = "https://clauding.de/en/rss.xml"

### EMAIL 
EMAIL_SOMMARIO_MAX_CARATTERI = 200

EMAIL_SEZIONI = [
    {
        "titolo": "📰 Italia",
        "colore": "#1a56a0",
        "fonti": ["Corriere", "Repubblica", "Sole24Ore", "Il Post"],
    },
    {
        "titolo": "🌍 World",
        "colore": "#b45309",
        "fonti": ["BBC News", "The Guardian", "NYT"],
    },
    {
        "titolo": "🤖 AI",
        "colore": "#6d28d9",
        "fonti": [
            "OpenAI",
            "Anthropic",
            "claude.dev",
            "Google Research",
            "Google DeepMind",
            "DeepSeek",
            
        ],
    },
]

EMAIL_SEZIONE_RESTANTI = {
    "titolo": "📝 Blog AI",
    "colore": "#15803d",
}

