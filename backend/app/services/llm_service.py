import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from app.services.model_config import (
    LIGHTNING_MODEL,
    SUPER_MODEL,
    NVIDIA_BASE_URL
)

# Locate the project's root .env file
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("NVIDIA_API_KEY")

if not api_key:
    raise ValueError("NVIDIA_API_KEY not found in .env")

client = OpenAI(
    base_url=NVIDIA_BASE_URL,
    api_key=api_key
)