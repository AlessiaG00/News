import logging
from src.scrapers import bbc, corriere, guardian, NYT, il_post, openai, repubblica, sole24ore, anthropic, google_deepmind, google_research, deepseek, deeplearning_ai, claude_dev, clauding

logger = logging.getLogger(__name__)

SCRAPERS = {
    "Corriere": corriere.get_top_story,
    "Repubblica": repubblica.get_top_story,
    "Sole24Ore": sole24ore.get_top_story,
    "Il Post": il_post.get_top_story,
    "BBC News": bbc.get_top_story,
    "The Guardian": guardian.get_top_story,
    "NYT": NYT.get_top_story,
    "OpenAI": openai.get_openai_latest,
    "Anthropic": anthropic.get_anthropic_latest,
    "claude.dev": claude_dev.get_claude_dev_latest,
    "Google Research": google_research.get_research_latest,
    "Google DeepMind": google_deepmind.get_deepmind_latest,
    "DeepSeek": deepseek.get_deepseek_latest,
    "DeepLearning.AI The Batch": deeplearning_ai.get_deeplearning_ai_latest,
    "DeepLearning.AI Data Points": deeplearning_ai.get_deeplearning_ai_data_points_latest,
    "DeepLearning.AI ML Research": deeplearning_ai.get_deeplearning_ai_research_latest,
    "Clauding": clauding.get_clauding_latest,
}


def get_all_articles() -> list[dict]:
    """
    Esegue tutti gli scraper e restituisce la lista degli articoli
    recuperati con successo. Se uno scraper fallisce, viene loggato
    e saltato, senza bloccare gli altri.
    """
    articoli = []

    for nome, funzione in SCRAPERS.items():
        try:
            articolo = funzione()
            if articolo and articolo.get("titolo"):
                articolo["fonte"] = nome  
                articoli.append(articolo)
            else:
                logger.warning(f"{nome}: nessun dato valido restituito")
        except Exception as e:
            logger.error(f"{nome}: errore durante lo scraping - {e}")

    return articoli