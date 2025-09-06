"""
Configuration settings for the Medical AI Core system
"""

import os
import json
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent
CONFIG_FILE = BASE_DIR / "config.json"

def load_config():
    """Load configuration from JSON file"""
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Fallback to default configuration
        return {
            "data_paths": {
                "csv_file": "data/medquad_processed.csv",
                "faiss_index": "data/faiss.index",
                "metadata": "data/metadata.pkl",
                "medquad_data": "data/medquad"
            },
            "models": {
                "embedding_model": "all-MiniLM-L6-v2",
                "rerank_model": "cross-encoder/ms-marco-MiniLM-L-6-v2",
                "llm_model": "gemini-1.5-flash"
            },
            "settings": {
                "default_top_k": 10,
                "max_contexts": 3,
                "max_words_preview": 40,
                "max_question_length": 60
            },
            "demo_queries": [
                "What are the common symptoms?",
                "How is this condition diagnosed?",
                "What treatment options are available?",
                "What causes this condition?",
                "Is this condition hereditary?"
            ]
        }

# Load configuration
config = load_config()

# Data paths
DATA_DIR = BASE_DIR / "data"
CSV_DATA_PATH = str(DATA_DIR / config["data_paths"]["csv_file"].split("/")[-1])
FAISS_INDEX_PATH = str(DATA_DIR / config["data_paths"]["faiss_index"].split("/")[-1])
METADATA_PATH = str(DATA_DIR / config["data_paths"]["metadata"].split("/")[-1])

# Model configurations
EMBEDDING_MODEL = config["models"]["embedding_model"]
RERANK_MODEL = config["models"]["rerank_model"]
LLM_MODEL = config["models"]["llm_model"]

# API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Retrieval settings
DEFAULT_TOP_K = config["settings"]["default_top_k"]
MAX_CONTEXTS = config["settings"]["max_contexts"]
MAX_WORDS_PREVIEW = config["settings"]["max_words_preview"]
MAX_QUESTION_LENGTH = config["settings"]["max_question_length"]

# Demo queries
DEMO_QUERIES = config["demo_queries"]
