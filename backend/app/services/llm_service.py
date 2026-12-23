
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.services.model_config import DEEPSEEK_BASE_URL

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise ValueError("DEEPSEEK_API_KEY not found in .env")

client = OpenAI(
    api_key=api_key,
    base_url=DEEPSEEK_BASE_URL,
)
