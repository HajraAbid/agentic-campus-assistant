"""Shared config.

Everyone imports from here. Do not hardcode paths or model names elsewhere.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent
DATA_RAW = ROOT / "data" / "raw"
INDEX_DIR = ROOT / "data" / "index"
REPORT_DIR = ROOT / "report"

# --- API keys (never commit .env) ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# --- Models ---
# Check https://console.groq.com/docs/models for a currently-served model id.
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", LLM_MODEL)
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

# --- RAG parameters (report these numbers in the paper) ---
CHUNK_TOKENS = int(os.getenv("CHUNK_TOKENS", "300"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
TOP_K = int(os.getenv("TOP_K", "5"))

# --- Verifier ---
MAX_RETRIES = 2  # hard cap required by the spec
