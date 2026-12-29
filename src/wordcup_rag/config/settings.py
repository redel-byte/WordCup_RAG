from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PDF_PATH = PROJECT_ROOT / "data" / "raw" / "FWC26regulationsEN.pdf"
CHROMA_DB = PROJECT_ROOT / "storage" / "chroma_db"
EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DEVICE = "cpu"
COLLECTION_NAME = "fifa_regulations"
FIRST_ARTICLE_PAGE = 8
LAST_ARTICLE_PAGE = 72
