"""
Central configuration. Reads from environment variables (.env file).
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Using Groq (free tier) instead of the Anthropic API for this demo,
    # to avoid requiring paid API credits. Swapping back to Claude later
    # only requires changing the client in evaluation_service.py /
    # chat_service.py back to anthropic.Anthropic — the prompts and JSON
    # schema are provider-agnostic.
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "./app/data/skill_fingerprint.db")

    # Behavioral signal thresholds (tune these as you collect real data)
    FAST_SUBMIT_SECONDS: int = 30        # suspiciously fast = possible guess/copy
    SLOW_SUBMIT_SECONDS: int = 900       # very slow = possible deep struggle
    HIGH_ITERATION_COUNT: int = 5        # many attempts before success


settings = Settings()
